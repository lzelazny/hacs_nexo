"""Check gate state transitions and callback lifecycle without Home Assistant."""

import asyncio
import importlib
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import Mock, patch


def _load_lock():
    package_name = "_nexo_lock_tests"
    package = ModuleType(package_name)
    package.__path__ = [str(Path(__file__).resolve().parents[1] / "custom_components" / "nexo")]
    stubs = {package_name: package, "websocket": ModuleType("websocket")}
    for name in (
        "homeassistant", "homeassistant.components", "homeassistant.components.lock",
        "homeassistant.config_entries", "homeassistant.core", "homeassistant.helpers",
        "homeassistant.helpers.entity_platform",
    ):
        stubs[name] = ModuleType(name)
    stubs["homeassistant.components.lock"].LockEntity = object
    stubs["homeassistant.config_entries"].ConfigEntry = SimpleNamespace
    stubs["homeassistant.core"].HomeAssistant = SimpleNamespace
    stubs["homeassistant.core"].callback = lambda function: function
    stubs["homeassistant.helpers.entity_platform"].AddEntitiesCallback = object
    bridge_stub = ModuleType(f"{package_name}.nexoBridge")
    bridge_stub.NexoBridge = object
    stubs[bridge_stub.__name__] = bridge_stub
    with patch.dict(sys.modules, stubs):
        return (
            importlib.import_module(f"{package_name}.lock"),
            importlib.import_module(f"{package_name}.nexo_gate"),
        )


LOCK, GATE = _load_lock()


def _entity(value):
    gate = GATE.NexoGate(Mock(), id=17, name="Driveway gate", state={"value": value})
    entity = LOCK.HANexoGate(gate)
    entity.async_write_ha_state = Mock()
    return entity, gate


def _state(entity):
    return entity.is_open, entity.is_locked, entity.is_opening, entity.is_locking


class GateStateTests(unittest.TestCase):
    def test_known_positions_report_open_and_locked(self):
        for value, expected in (
            (1, (True, False, False, False)),
            (2, (False, True, False, False)),
        ):
            with self.subTest(value=value):
                entity, _ = _entity(value)
                self.assertEqual(_state(entity), expected)

    def test_unknown_start_has_no_assumed_position_or_direction(self):
        for value in (0, 3, 255, None):
            with self.subTest(value=value):
                entity, _ = _entity(value)
                self.assertEqual(_state(entity), (None, None, False, False))

    def test_existing_entity_identity_is_preserved(self):
        entity, _ = _entity(2)
        self.assertEqual(entity.unique_id, "17")
        self.assertEqual(entity.name, "Driveway gate")
        self.assertEqual(LOCK.DOMAIN, "nexo")


class GateUpdateTests(unittest.IsolatedAsyncioTestCase):
    async def _publish(self, entity, gate, value):
        written = asyncio.Event()
        states = []

        def write_state():
            states.append(_state(entity))
            written.set()

        entity.async_write_ha_state = Mock(side_effect=write_state)
        gate.state = {"value": value}
        gate.publish_update(asyncio.get_running_loop())
        await asyncio.wait_for(written.wait(), timeout=1)
        entity.async_write_ha_state.assert_called_once()
        return states[0]

    async def test_intermediate_states_follow_last_known_endpoint(self):
        for initial, expected in (
            (1, (None, None, False, True)),
            (2, (None, None, True, False)),
        ):
            entity, gate = _entity(initial)
            await entity.async_added_to_hass()
            for value in (0, 3, 255, None):
                with self.subTest(initial=initial, value=value):
                    self.assertEqual(await self._publish(entity, gate, value), expected)
            await entity.async_will_remove_from_hass()

    async def test_full_cycles_update_direction_before_writing_state(self):
        entity, gate = _entity(2)
        await entity.async_added_to_hass()
        sequence = (
            (0, (None, None, True, False)),
            (255, (None, None, True, False)),
            (1, (True, False, False, False)),
            (3, (None, None, False, True)),
            (None, (None, None, False, True)),
            (2, (False, True, False, False)),
            (0, (None, None, True, False)),
            (1, (True, False, False, False)),
        )
        for value, expected in sequence:
            with self.subTest(value=value, expected=expected):
                self.assertEqual(await self._publish(entity, gate, value), expected)
        await entity.async_will_remove_from_hass()

    async def test_unknown_start_learns_first_known_endpoint(self):
        for endpoint, expected in (
            (1, (None, None, False, True)),
            (2, (None, None, True, False)),
        ):
            with self.subTest(endpoint=endpoint):
                entity, gate = _entity(255)
                await entity.async_added_to_hass()
                self.assertEqual(
                    await self._publish(entity, gate, 0), (None, None, False, False)
                )
                await self._publish(entity, gate, endpoint)
                self.assertEqual(await self._publish(entity, gate, 3), expected)
                await entity.async_will_remove_from_hass()

    async def test_callback_is_removed_on_unload_and_restored_on_reload(self):
        entity, gate = _entity(2)
        await entity.async_added_to_hass()
        self.assertEqual(len(gate._callbacks), 1)
        await self._publish(entity, gate, 0)
        await entity.async_will_remove_from_hass()
        self.assertEqual(gate._callbacks, set())
        await entity.async_added_to_hass()
        self.assertEqual(len(gate._callbacks), 1)
        await self._publish(entity, gate, 1)
        await entity.async_will_remove_from_hass()
        self.assertEqual(gate._callbacks, set())

    async def test_lock_and_unlock_keep_existing_toggle_command(self):
        entity, gate = _entity(2)
        await entity.async_lock()
        await entity.async_unlock()
        messages = [json.loads(call.args[0]) for call in gate.web_socket.send.call_args_list]
        self.assertEqual(messages, [{"type": "resource", "id": 17, "cmd": {"operation": 2}}] * 2)


if __name__ == "__main__":
    unittest.main()
