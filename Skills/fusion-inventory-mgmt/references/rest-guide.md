# REST guide: items, stock, cost

Base: `https://<pod>/fscmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest`.
Payloads follow Oracle's published examples; the values are samples.

## Conventions

- **Auth.** OAuth or basic auth over TLS, as a user with the right job role **and** data access to the business unit, ledger, book or
  organization involved. An empty `items` list often means missing access, not missing data.
- **Content type** for create and update: `application/vnd.oracle.adf.resourceitem+json`. For `/action/` calls:
  `application/vnd.oracle.adf.action+json`.
- **Dates** are `YYYY-MM-DD`. Load files use `YYYY/MM/DD`.
- **Query:** `q=Field='value';Other>10`, `fields=`, `expand=`, `onlyData=true`, `limit`, `offset`. Page until `hasMore` is false.
- **IDs in the path** named `{...UniqID}` are hash keys: take them from the record's `self` link. Others are plain numbers.
- **Field casing** varies between bodies (`PascalCase`) and some action bodies (`camelCase`). `fusion.py check` tells you.
- **A timeout isn't a failure.** Read before retrying, or you may create a duplicate.

## Items

`POST itemsV2`, in the master organization first:

```json
{
  "OrganizationCode": "V1",
  "ItemClass": "Example Class",
  "ItemNumber": "EX-1001",
  "ItemDescription": "Example widget"
}
```

- Send `Template` too if the class relies on one for its defaults.
- **Assign to another organization:** post the same item number with that `OrganizationCode`.
- Categories, revisions and suppliers are children: `ItemCategory`, `ItemRevision`, `ItemSupplierAssociation`.
- Find one: `GET itemsV2?finder=ItemRF;ItemNumber=EX-1001,OrganizationCode=V1`.
- Several at once: a batch request to the base URL with `{"parts": [...]}`, content type `application/vnd.oracle.adf.batch+json`. For more than
  a few hundred, use the load file.

## Post a stock movement

**Straight away:** `POST inventoryTransactions`

```json
{
  "transactionLines": [{
    "OrganizationId": 207,
    "Item": "EX-1001",
    "Subinventory": "Stores",
    "TransactionType": "Miscellaneous Receipt",
    "TransactionUnitOfMeasure": "Each",
    "TransactionQuantity": 500,
    "TransactionDate": "2027-01-15"
  }]
}
```

Read `ReturnStatus`, `ErrorCode` and `ErrorExplanation` in the answer: a failed movement can still return 200 or 201.

**Staged, with lots or serials:** `POST inventoryStagedTransactions`, nesting `lots` and `serials`. Then use its action `processByHeader`, or let the
scheduled process pick it up. Rows that fail stay there with their error.

Issues are negative quantities. A miscellaneous receipt or issue needs an account, directly or through an alias.

## Read stock

```
GET onhandQuantityDetails?q=InventoryItemId=300100001;OrganizationId=207&onlyData=true
GET inventoryOnhandBalances?q=ItemNumber='EX-1001';OrganizationCode='M1'
GET inventoryCompletedTransactions?q=...
```

`onhandQuantityDetails` also gives reserved, inbound and consigned quantities. On-hand isn't the same as available.

## Setup and control

- `subinventories`: post `SecondaryInventoryName`, `OrganizationCode`, `Description` and the control fields. Copy an existing one of the same
  kind rather than starting blank.
- `inventoryItemLots`: `{"OrganizationId": 207, "InventoryItemId": 663914, "LotNumber": "LOT-1"}`.
- `POST unitOfMeasureConversions` with `{"FromUOM": "C12", "ToUOM": "Ea"}` **calculates** a factor. It doesn't create a conversion.

## Cost

- Read: `itemCosts`, `standardCosts`.
- `POST standardCosts` with `StandardCostDetails` (`CostElementCode`, `UnitCost`). Oracle publishes no example; follow the schema and prove it in a
  test pod.
- `POST costAdjustments` changes the cost of a receipt already made. It moves ledger value: get the cost accountant's yes.
