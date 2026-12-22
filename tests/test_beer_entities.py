"""Regression tests for active beer sensor and temperature control."""
from unittest.mock import MagicMock

from custom_components.perfectdraft.entity import catalogue_attributes
from custom_components.perfectdraft.number import PerfectDraftIdealTemperatureNumber
from custom_components.perfectdraft.sensor import (
    PerfectDraftSensor,
    SENSOR_DESCRIPTIONS,
)


def test_beer_sensor_runtime_metadata():
    coordinator = MagicMock()
    coordinator.data = {
        "_machine_id": "test-machine",
        "_active_keg": {"keg": {"@id": "/api/kegs/99999"}},
        "_beer_data": {"local_catalogue": {
            "99999": {"name": "New Beer", "serving_temperature": "4°C",
                      "image_url": "https://example.com/beer.png"}
        }},
    }
    description = next(d for d in SENSOR_DESCRIPTIONS if d.key == "beer_name")
    sensor = PerfectDraftSensor(coordinator, description)
    assert sensor.native_value == "New Beer"
    assert sensor.extra_state_attributes["ideal_temperature"] == 4
    assert sensor.entity_picture == "https://example.com/beer.png"
    number = PerfectDraftIdealTemperatureNumber(coordinator)
    assert number.native_value == 4
    assert number.available
    coordinator.data["_active_keg"] = {"keg": "/api/kegs/31747"}
    assert sensor.native_value == "Budweiser"
    assert number.native_value == 3
    coordinator.data["_active_keg"] = {}
    assert sensor.native_value is None
    assert number.native_value is None
    assert not number.available


def test_catalogue_attributes_from_live_range():
    data = {"_beer_data": {"available_beers": {"products": [
        {"bp_product_id": 99999, "name": "New Beer", "serving_temperature": "5°C",
         "image_url": "https://example.com/beer.png"}
    ]}}}
    attrs = catalogue_attributes("99999", data)
    assert attrs["name"] == "New Beer"
    assert attrs["ideal_temperature"] == 5
    assert attrs["image_url"] == "https://example.com/beer.png"
