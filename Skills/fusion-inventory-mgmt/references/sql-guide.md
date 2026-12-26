# SQL guide: items, stock, cost

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- **An item has a row per organization.** Always join on `INVENTORY_ITEM_ID` **and** `ORGANIZATION_ID`.
- The organization's code is in `INV_ORG_PARAMETERS`. Its master is `MASTER_ORGANIZATION_ID`.
- Descriptions are in `EGP_SYSTEM_ITEMS_TL`, by `LANGUAGE`.
- On-hand detail has a row per receipt layer: sum it. `PRIMARY_TRANSACTION_QUANTITY` is in the primary unit, so use that for totals.
- `INV_UOM_CONVERSIONS` rows with `INVENTORY_ITEM_ID` 0 are the standard conversions; other rows are for one item.

## On-hand by location

```sql
SELECT p.organization_code, i.item_number, q.subinventory_code, loc.locator_name, q.lot_number, q.revision,
       i.primary_uom_code, SUM(q.primary_transaction_quantity) AS on_hand
FROM   inv_onhand_quantities_detail q
JOIN   egp_system_items_b i
       ON i.inventory_item_id = q.inventory_item_id AND i.organization_id = q.organization_id
JOIN   inv_org_parameters p ON p.organization_id = q.organization_id
LEFT JOIN inv_item_locations loc
       ON loc.inventory_location_id = q.locator_id AND loc.organization_id = q.organization_id
GROUP  BY p.organization_code, i.item_number, q.subinventory_code, loc.locator_name, q.lot_number, q.revision,
       i.primary_uom_code
```

## Item import errors

```sql
SELECT it.item_number, it.organization_code, it.confirm_status, e.error_column_name, e.message_name, e.message_text
FROM   egp_system_items_interface it
JOIN   egp_import_errors e
       ON e.transaction_id = it.transaction_id AND e.request_id = it.request_id
WHERE  it.batch_id = :p_batch_id
AND    e.message_severity = 'E'
```

Joining on the request alone pairs every item with every error. Leaving out the severity adds trace and success messages.

## Movement errors

```sql
SELECT t.organization_name, t.item_number, t.transaction_type_name, t.transaction_quantity,
       t.error_code, t.error_explanation
FROM   inv_transactions_interface t
WHERE  t.error_code IS NOT NULL
```

## Which organizations hold an item

```sql
SELECT p.organization_code, i.item_number, i.inventory_item_status_code, i.stock_enabled_flag,
       i.mtl_transactions_enabled_flag, i.lot_control_code, i.serial_number_control_code
FROM   egp_system_items_b i
JOIN   inv_org_parameters p ON p.organization_id = i.organization_id
WHERE  i.item_number = :p_item
```

## Tie out a conversion

1. Items: count by organization, and by class, against the source.
2. Quantity by organization and subinventory **in the primary unit**, from the on-hand query.
3. Lots and serials: counts, and the oldest and newest expiry.
4. Value: quantity times cost by cost organization, against the inventory account in the ledger, after cost processing and accounting ran.
5. The conversion offset account is at zero.
