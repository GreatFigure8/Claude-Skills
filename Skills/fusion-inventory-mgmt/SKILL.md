---
name: fusion-inventory-mgmt
description: Create, change, transact, query and convert items, item categories, units of measure, subinventories, on-hand stock, lots, serials and standard costs in Oracle Fusion Cloud SCM, across REST APIs (itemsV2, subinventories, inventoryStagedTransactions, onhandQuantityDetails, standardCosts), FBDI load files (EGP_SYSTEM_ITEMS_INTERFACE, INV_TRANSACTIONS_INTERFACE with lots and serials, standard costs) and the EGP_, INV_ and CST_ tables. Use whenever someone builds or debugs one of those calls or files, clears item import or transaction errors, writes SQL or BIP on items, on-hand, movements or cost, asks which table, interface column or resource holds a field, or uploads an item master, stock balance, lot, serial or cost extract to profile it, reconcile quantity and value, or judge load-readiness. Triggers include item class, template, organization assignment, miscellaneous receipt, inventory organization, UOM conversion. Not for purchase or sales orders, manufacturing, planning, or warehouse shipping.
---

# Fusion inventory and item management

What you stock, where it is, how much there is and what it's worth, in three views: **REST** resources, **FBDI** load files, and
**tables**. Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / load file / REST resource holds X | `references/crosswalk.md` |
| Create an item, post a stock movement, read on-hand or cost by REST | `references/rest-guide.md` |
| Build or debug an item, on-hand or standard cost load | `references/fbdi-guide.md` |
| Write SQL or a BIP data model; read import errors; tie out | `references/sql-guide.md` |
| Profile a client's stock balance or cost extract | `references/profiling-onhand.md` |
| Check stock data for load-readiness | `references/validation-onhand.md` |
| Lessons from past projects: item import errors, UOM, org assignment | `references/learnings.md` |
| See the depth expected of a profile | `references/example-onhand.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find lot expiration               # search REST, tables and load files
python scripts/fusion.py rest itemsV2 --writable           # methods, finders, fields you may send
python scripts/fusion.py fbdi INV_TRANSACTIONS_INTERFACE   # CSV columns in file order, template, process
python scripts/fusion.py table EGP_SYSTEM_ITEMS_B uom      # key, or columns matching a word
python scripts/fusion.py check POST subinventories b.json  # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"itemsV2`, `references/fbdi/files.jsonl` by `"t":"INV_`,
`references/tables/*.jsonl` by `"t":"EGP_`.

## REST or FBDI?

| Situation | Use |
|---|---|
| A few items, or changes from another system as they happen | REST `itemsV2` |
| Item master conversion or mass change | Item FBDI |
| One stock movement that needs an answer now | REST `inventoryTransactions` |
| Opening stock, or a large batch of movements | Inventory transaction FBDI |
| Reading stock for a few items | REST `onhandQuantityDetails`; SQL for the whole warehouse |

## Rules that hold in every layer

1. **An item exists per organization.** Create it in the master organization, then assign it to each stocking organization.
2. **Order:** units of measure, item classes, items, organization assignments, subinventories and locators, costs, then stock.
3. **You can't set a stock balance.** Quantity changes only through a transaction, dated in an open period.
4. **Lot, serial, revision and locator control come from the item and subinventory.** The transaction must supply exactly those.
5. **Serial count equals quantity;** lot quantities add up to it.
6. **Quantity in the right unit.** A case loaded as each is wrong by the pack size and still loads cleanly.
7. **Cost before stock.** Receipts with no cost post at zero or stop in costing.
8. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use `GET .../describe`.

## Safety

- Before anything that writes to a pod, show the request, name the pod **and organization**, and get a yes. A posted transaction can't be
  deleted, only reversed by another.
- Take extra care with `performBulkAction` and `deleteByHeader` on staged transactions, item delete groups, and publishing standard costs,
  which revalues stock.
- Never write credentials into a command or file. SQL here is read-only.
