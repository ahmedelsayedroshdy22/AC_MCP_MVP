from app.config_manager import add_device, remove_device, get_device

def test_device_crud():
    config = {"devices": []}
    device = {"id": "lab", "name": "Lab", "base_url": "http://127.0.0.1"}
    add_device(config, device)
    assert get_device(config, "lab")["name"] == "Lab"
    remove_device(config, "lab")
    assert config["devices"] == []
