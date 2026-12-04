from homeassistant.components.sensor import (
    DOMAIN as SENSOR_DOMAIN,
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
import datetime
from .const import DOMAIN, VERSION
from .data_client import StateGridDataClient
from .coordinator import StateGridCoordinator

UNIT_YUAN = "元"
# 金额那几格不带 device_class：HA 的 monetary 要求单位是 ISO 货币代码，而"元"不是——
# 前端（button-card 这类）会把 unit_of_measurement 当货币代码丢给 Intl.NumberFormat，
# 直接抛 Invalid currency code、金额显示成空白。core 侧不校验，所以日志里看不出问题。
# 图标原本是靠 device_class 给的，去掉之后得自己点名，不然这五格会退回默认图标。
ICON_YUAN = "mdi:cash"
ENTITY_ID_SENSOR_FORMAT = SENSOR_DOMAIN + ".state_grid_"

SENSOR_TYPES = [
    {
        "key": "balance",
        "name": "账户余额",
        "native_unit_of_measurement": UNIT_YUAN,
        "icon": ICON_YUAN,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "esti_amt",
        "name": "本月电费",
        "native_unit_of_measurement": UNIT_YUAN,
        "icon": ICON_YUAN,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "history_owe",
        "name": "历史欠费",
        "native_unit_of_measurement": UNIT_YUAN,
        "icon": ICON_YUAN,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "year_ele_num",
        "name": "年度累计用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "year_p_ele_num",
        "name": "年度累计峰用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "year_v_ele_num",
        "name": "年度累计谷用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "year_n_ele_num",
        "name": "年度累计平用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "year_t_ele_num",
        "name": "年度累计尖用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "year_ele_cost",
        "name": "年度累计电费",
        "native_unit_of_measurement": UNIT_YUAN,
        "icon": ICON_YUAN,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "last_month_ele_num",
        "name": "上个月用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "last_month_ele_cost",
        "name": "上个月电费",
        "native_unit_of_measurement": UNIT_YUAN,
        "icon": ICON_YUAN,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "last_month_meter_num",
        "name": "上个月抄表",
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "month_ele_num",
        "name": "当月累计用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "month_p_ele_num",
        "name": "当月累计峰用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "month_v_ele_num",
        "name": "当月累计谷用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "month_n_ele_num",
        "name": "当月累计平用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "month_t_ele_num",
        "name": "当月累计尖用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "daily_ele_num",
        "name": "日总用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "daily_p_ele_num",
        "name": "日峰用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "daily_v_ele_num",
        "name": "日谷用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "daily_n_ele_num",
        "name": "日平用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "daily_t_ele_num",
        "name": "日尖用电",
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "device_class": SensorDeviceClass.ENERGY,
        "state_class": SensorStateClass.TOTAL,
    },
    {
        "key": "recent_30_daily_ele_list",
        "name": "最近30天每日用电",
    },
    {
        "key": "recent_12_monthly_ele_list",
        "name": "最近12个月每月用电",
    },
    {
        "key": "daily_lasted_date",
        "name": "最新日用电日期",
    },
    {
        "key": "refresh_time",
        "name": "最近刷新时间",
    },
]


def resolve_meter_identity(door_account):
    """户号在设备名 / 型号里的显示来源。

    App 登录响应的 `powerUserList` 里，后加的那块表常常只带回最少几个键，不带
    `elecAddr_dst` / `consName_dst`。这两个键**只影响显示**——以前是硬下标，一块表缺键就
    KeyError，把整个 sensor 平台的 setup 掀掉，同账号其他表的实体也一个都建不出来。
    """
    cons_no = door_account.get("consNo_dst") or door_account.get("consNo") or ""
    name = (door_account.get("elecAddr_dst") or door_account.get("elecAddr")
            or door_account.get("consName_dst") or door_account.get("consName")
            or ("户号 " + cons_no if cons_no else "未知户号"))
    owner = door_account.get("consName_dst") or door_account.get("consName") or ""
    model = "户号：" + (owner + " - " + cons_no if owner and cons_no else (cons_no or "未知"))
    return cons_no, name, model


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    data_client: StateGridDataClient = hass.data[DOMAIN]
    coordinator = StateGridCoordinator(hass)
    data_client.coordinator = coordinator
    await coordinator.async_config_entry_first_refresh()
    door_account_list = data_client.get_door_account_list()
    entities: list[StateGridSensor] = []
    for door_account in door_account_list:
        for sensor_type in SENSOR_TYPES:
            entities.append(
                StateGridSensor(
                    door_account, sensor_type, entry.entry_id, coordinator
                )
            )
    async_add_entities(entities)


class StateGridSensor(CoordinatorEntity[StateGridCoordinator], SensorEntity):
    """单个国家电网传感器实体。"""

    _attr_has_entity_name = True
    _unrecorded_attributes = frozenset(
        {"recent_30_daily_ele_list", "recent_12_monthly_ele_list", "refresh_time"}
    )

    def __init__(
        self,
        door_account,
        sensor_type,
        entry_id: str,
        coordinator: StateGridCoordinator,
    ) -> None:
        super().__init__(coordinator)
        self.door_account = door_account
        self.sensor_type = sensor_type
        cons_no, device_name, device_model = resolve_meter_identity(door_account)
        self._cons_no = cons_no
        key = sensor_type["key"]
        self.entity_id = (
            SENSOR_DOMAIN + ".state_grid" + "_" + cons_no + "_" + key
        )
        self._attr_name = sensor_type["name"]
        self._attr_unique_id = entry_id + "-" + cons_no + "-" + key
        if "device_class" in sensor_type:
            self._attr_device_class = sensor_type["device_class"]
        if "icon" in sensor_type:
            self._attr_icon = sensor_type["icon"]
        if "state_class" in sensor_type:
            self._attr_state_class = sensor_type["state_class"]
        if "native_unit_of_measurement" in sensor_type:
            self._attr_native_unit_of_measurement = sensor_type[
                "native_unit_of_measurement"
            ]
        self._attr_device_info = {
            "name": device_name,
            "identifiers": {(DOMAIN, cons_no)},
            "sw_version": VERSION,
            "manufacturer": "国家电网",
            "model": device_model,
        }

    @property
    def native_value(self):
        """主状态值。"""
        data = self.coordinator.data[self._cons_no]
        key = self.sensor_type["key"]
        if key in ("recent_30_daily_ele_list", "recent_12_monthly_ele_list"):
            return "图表"
        return data.get(key)

    @property
    def extra_state_attributes(self):
        """图表实体附加 graph 属性。"""
        data = self.coordinator.data[self._cons_no]
        key = self.sensor_type["key"]
        if key == "recent_30_daily_ele_list":
            return {"graph": data.get("recent_30_daily_ele_list", [])}
        elif key == "recent_12_monthly_ele_list":
            return {"graph": data.get("recent_12_monthly_ele_list", [])}
        return {}
