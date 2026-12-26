# Crosswalk: business object, load file, table, REST resource

## Items

| Object | FBDI interface table | Main tables | REST |
|---|---|---|---|
| Item, and its organization assignment | `EGP_SYSTEM_ITEMS_INTERFACE` | `EGP_SYSTEM_ITEMS_B`, `EGP_SYSTEM_ITEMS_TL` | `itemsV2` |
| Revision | `EGP_ITEM_REVISIONS_INTERFACE` | `EGP_ITEM_REVISIONS_B` | `itemsV2/ItemRevision` |
| Category assignment | `EGP_ITEM_CATEGORIES_INTERFACE` | `EGP_ITEM_CATEGORIES`, `EGP_CATEGORIES_B`, `EGP_CATEGORY_SETS_B` | `itemsV2/ItemCategory`, `itemCatalogs` |
| Extended attributes | `EGO_ITEM_INTF_EFF_B`, `EGO_ITEM_INTF_EFF_TL` | see the pod | `itemsV2/ItemEffCategory` |
| Supplier association | `EGO_ITEM_ASSOCIATIONS_INTF` | see the pod | `itemsV2/ItemSupplierAssociation` |
| Cross-reference, related item | `EGP_ITEM_RELATIONSHIPS_INTF` | `EGP_ITEM_RELATIONSHIPS_B` | `relatedItemRelationships` |
| Supplier or customer part number | `EGP_TRADING_PARTNER_ITEMS_INTF` | `EGP_TRADING_PARTNER_ITEMS` | `tradingPartnerItemsV2` |
| Item class, template, status | setup | `EGP_ITEM_CLASSES_B` | `itemClassesV2`, `itemTemplates`, `itemStatuses` |
| Unit of measure and conversion | setup | `INV_UNITS_OF_MEASURE_B`, `INV_UOM_CONVERSIONS`, `INV_UOM_CLASS_CONVERSIONS` | `unitsOfMeasure`, `unitOfMeasureClasses`; `unitOfMeasureConversions` calculates |
| Import errors | - | `EGP_IMPORT_ERRORS` | `itemBatches` |

## Stock

| Object | FBDI interface table | Main tables | REST |
|---|---|---|---|
| Inventory organization | setup | `INV_ORG_PARAMETERS` | `inventoryOrganizations` |
| Subinventory | none here | `INV_SECONDARY_INVENTORIES` | `subinventories` |
| Locator | none here | `INV_ITEM_LOCATIONS` | `activeLocators`, read only |
| Item in a subinventory (min-max) | none here | `INV_ITEM_SUB_INVENTORIES` | `subinventoryItems` |
| Movement | `INV_TRANSACTIONS_INTERFACE` | `INV_MATERIAL_TXNS` | `inventoryStagedTransactions`, `inventoryTransactions`; done ones in `inventoryCompletedTransactions` |
| Lot on a movement | `INV_TRANSACTION_LOTS_INTERFACE` | `INV_LOT_NUMBERS` | `inventoryStagedTransactions/lots`, `inventoryItemLots` |
| Serial on a movement | `INV_SERIAL_NUMBERS_INTERFACE` | `INV_SERIAL_NUMBERS` | `inventoryStagedTransactions/serials`, `inventoryItemSerialNumbers` |
| On-hand | none: load movements | `INV_ONHAND_QUANTITIES_DETAIL` | `inventoryOnhandBalances`, `onhandQuantityDetails`, read only |
| Reservation | none here | see the pod | `inventoryReservations` |
| Balance message from another warehouse system | `INV_BALANCE_TXNS_INT` | see the pod | none here |

## Cost

| Object | FBDI interface table | Main tables | REST |
|---|---|---|---|
| Standard cost | `CST_INTERFACE_STD_COST_HEADERS`, `CST_INTERFACE_STD_COST_DETAILS` | `CST_STD_COSTS`, `CST_STD_COST_DETAILS` | `standardCosts` |
| Cost on an incoming movement | `CST_I_INCOMING_TXN_COSTS` | see the pod | `inventoryStagedTransactions/costs` |
| Current item cost | - | see the pod | `itemCosts`, read only |
| Cost adjustment | none here | see the pod | `costAdjustments` |
| Cost organization, book | setup | `CST_COST_INV_ORGS`, `CST_COST_ORG_BOOKS` | `costInventoryOrgsLOV` |

## Names that differ between layers

| Meaning | Load file | Table | REST |
|---|---|---|---|
| Item class | `ITEM_CATALOG_GROUP_NAME` | `ITEM_CATALOG_GROUP_ID` | `ItemClass` |
| Primary unit | `PRIMARY_UOM_NAME` (the name) | `PRIMARY_UOM_CODE` | see `fusion.py rest itemsV2` |
| Organization | `ORGANIZATION_CODE` for items, `ORGANIZATION_NAME` for movements | `ORGANIZATION_ID` | `OrganizationCode`, `OrganizationName` |
| On-hand quantity | - | `TRANSACTION_QUANTITY`, `PRIMARY_TRANSACTION_QUANTITY` | `PrimaryQuantity`, `OnhandQuantity` |
