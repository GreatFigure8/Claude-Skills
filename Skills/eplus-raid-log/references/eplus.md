# ePlus Zenith Program — project reference

Read this before writing any RAID. It tells you how to name systems correctly and which Module and Workstream a topic belongs to. This file is background for spelling and categorization only; it is never a source for a RAID. Picklist values themselves live in `assets/config.json`; this file explains how to choose between them.

## Program context

- Client: ePlus inc. Target: Oracle Fusion Cloud, delivered in phases. Current phase: Blueprint (`current_phase` in config is the value to use).
- Phase 1 replaces Great Plains (financials). Phase 2 replaces SalesTrak/BOM (quote/order).
- Legacy systems (spell them this way, since transcripts often garble them): Great Plains (GP), SalesTrak/BOM, OpenAir (services/projects), D365 CRM, Körber WMS.
- Körber WMS is retained permanently. It handles quantity and execution only; it does not cost.
- Material flows used in design: Services, Intangible-Internal, Customer Owned, ePlus Owned, Dropship.

## People

Names, orgs and owners are covered in `people.md` and `roster.md`; follow those, not this file. Who counts as Hackett is decided by `hackett_team` in `assets/config.json`.

## Choosing the Module

Use the exact dropdown value from `assets/config.json` (63 values, confirmed from the Smartsheet dropdown). Pick the module where the Oracle work will actually happen, not where the topic was discussed.

| Topic | Module |
|---|---|
| Item master, item attributes, item classes | Product Hub |
| Inventory orgs, subinventories, transfers, cycle counts, on-hand, receipts and receiving, Körber quantity sync (functional side) | Inventory Management |
| Warehouse execution in Oracle | Warehouse Management |
| Cost method, valuation, cost accounting, cost of goods | Cost Management |
| Min-max and replenishment | Replenishment Planning |
| Supply planning | Supply Planning |
| Demand planning and forecasting | Demand Management |
| Available-to-promise and sourcing rules for orders | Global Order Promising |
| Dropship, back-to-back and fulfilment orchestration across orders and POs | Supply Chain Orchestration |
| Freight and shipping carriers | Transportation Management |
| Configured items and configuration rules | Configurator |
| Trade compliance | Global Trade Management |
| Installed base and customer-deployed assets | Installed Base |
| Asset maintenance | Maintenance |
| Requisitions, POs, approvals/DOA for purchasing | Purchasing |
| Employee requisitioning | Self Service Procurement |
| Sourcing events and negotiations | Sourcing |
| Supplier onboarding and supplier self-service | Supplier Portal |
| Supplier qualification | Supplier Qualification Management |
| Supplier and purchase agreements | Procurement Contracts |
| Sales orders, order management, fulfilment rules | Order Management |
| Price lists and discounting | Pricing |
| Quotes and configure-price-quote | CPQ |
| Accounts, opportunities, sales pipeline | Sales Automation |
| Customer master | Customer Data Management |
| Subscriptions and service contracts | Subscription Management |
| Customer service cases | B2B Service |
| Field service and service orders | Field Service |
| COA, journals, ledgers, periods | General Ledger |
| Intercompany | Intercompany |
| Accounting rules for subledgers | Subledger Accounting |
| AP invoices | Payables |
| Payment runs and disbursements | Payments |
| AR, invoicing to customers | Receivables |
| Collections | Advanced Collections |
| Revenue recognition | Revenue Management |
| Fixed assets | Assets |
| Leases | Lease Accounting |
| Bank accounts, cash positioning, reconciliation | Cash Management |
| Employee expenses | Expenses |
| Tax setup and rules in Oracle | Tax |
| The external tax engine (Avalara / Vertex) | Third-Party Tax Engine (Avalara / Vertex – TBD) |
| Project costing | Project Costing |
| SOX and access controls | Risk Management (Advanced Controls) |
| Account reconciliations (EPM) | Account Reconciliation |
| Hierarchy and master data governance (EPM) | Enterprise Data Management |
| Consolidation and close | Financial Consolidation & Close |
| Budgeting and forecasting (EPM) | Planning |
| Profitability and cost allocation | Profitability & Cost Management |
| Board books and narrative reports | Narrative Reporting |
| Tax provision and tax reporting | Tax Reporting |
| Pixel-perfect reports and documents | BI Publisher |
| Transactional real-time reports | OTBI |
| Prebuilt analytics and data warehouse | Fusion Data Intelligence |
| Analytics and dashboards on OAC | Oracle Analytics Cloud |
| Data conversion and loads | FBDI / HDL & conversion tooling |
| Integrations and interfaces (e.g., Körber WMS, D365, B2B) | Oracle Integration Cloud |
| PaaS extensions and custom applications | OCI (PaaS) |
| Roles, user access, security setup | Security Console & Role Management |
| In-app guidance for training and adoption | Oracle Guided Learning |
| PMO, governance, OCM and other program-level items with no Oracle module | N/A – Program-level |
| The item genuinely spans several modules | Multiple / Cross-module |

"None" is in the dropdown too, but its use alongside "N/A – Program-level" hasn't been defined; don't use it. If a topic spans modules, choose the one that owns the decision or the work and mention the others in the Description; use "Multiple / Cross-module" only when no single module owns it.

## Choosing the Workstream

The Integrated RAID Log organizes items by Workstream (a process area).

Workstream has a confirmed set of 65 values in `assets/config.json`, taken from the Smartsheet dropdown. Each starts with a process prefix:

| Prefix | Meaning |
|---|---|
| P2P | Procure to pay |
| P2R | Plan to replenish: items, planning, inventory, warehouse, costing |
| Q2C | Quote to cash |
| R2R | Record to report |
| A2R | Acquire to retire: fixed assets and leases |
| P2PF | Plan to perform: EPM planning and reporting |
| DA | Data and analytics |
| XF | Cross-functional: PMO, OCM, data conversion, technical, security |

Pick the one value that matches what the item is about. Copy it exactly, including the en dash ( – ). If two fit (e.g., a dropship item could be "P2P – Purchase order management (incl. drop-ship / back-to-back)" or "Q2C – Order management & orchestration"), ask.

Pod and Process are formulas in the Smartsheet, so they're delivered blank. That's also true of Assigned Org and the Functional Lead, Technical SME and OCM Lead columns.
