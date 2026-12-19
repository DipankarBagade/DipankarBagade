# Open Purchase Order & Shortage Report

**Self-initiated procurement case study for Flex's Coimbatore analyst role.** All parts, orders, dates, supplier codes and actions are illustrative. This simulation uses no company records.

## Decision for the morning review

At 09:00 IST on 16 December 2026, confirmed supply covers **380 of 500 boards** planned for 18 December. Materials must clear receiving by **16:00 IST on 17 December**.

Two PO lines are overdue. I would request early delivery of **120 microcontrollers** and ask receiving to verify **80 connectors already at the dock**. Placing a second order for those connectors could create excess stock. The 200 outstanding microcontrollers also exceed the immediate shortage, so I would ask for a split delivery.

| Recovery by the cut-off | Boards covered | Boards short |
|---|---:|---:|
| No further action | 380 | 120 |
| Only the connectors clear receiving | 380 | 120 |
| Only the 120 microcontrollers arrive and clear inspection | 420 | 80 |
| Both issues are resolved | 500 | 0 |

All four scenarios assume that the confirmed 200 regulators arrive and clear inspection on time. If they miss the cut-off, the 300 regulators in stock cap output at 300 boards.

## 1. Open Purchase Order Report

One line per PO in this example. Dates are in December 2026. Posted units are cumulative goods receipts against the order. The open balance excludes posted units.

| PO | Supplier | Component | Ordered | Posted | Open | Due | Latest status |
|---|---|---|---:|---:|---:|---|---|
| 4101 | S01 | Microcontroller | 600 | 400 | 200 | 15 Dec | Supplier now expects delivery on 21 Dec |
| 4102 | S02 | Connector | 500 | 420 | 80 | 14 Dec | At dock, pending inspection and posting |
| 4103 | S03 | Relay | 300 | 0 | 300 | 17 Dec | Awaiting order confirmation |
| 4104 | S04 | Capacitor | 1,000 | 0 | 1,000 | 22 Dec | Review possible excess |
| 4105 | S05 | Regulator | 200 | 0 | 200 | 17 Dec | Confirmed before cut-off |

**Past dues.** Two of five open lines (40%) are past their original due dates. The connector line is overdue in the ERP. The delivery note and dock timestamp are needed before attributing that delay to the supplier.

## 2. Shortage Report

Usable stock is net of consumption and already includes posted receipts. Firm inbound includes only additional quantities confirmed to be available by the cut-off. Unverified dock receipts are excluded.

| Component | Units per board | Required | Usable stock | Firm inbound | Shortage | Boards covered by part |
|---|---:|---:|---:|---:|---:|---:|
| Microcontroller | 1 | 500 | 380 | 0 | 120 | 380 |
| Connector | 1 | 500 | 420 | 0 | 80 | 420 |
| Relay | 1 | 500 | 520 | 0 | 0 | 520 |
| Capacitor | 2 | 1,000 | 1,250 | 0 | 0 | 625 |
| Regulator | 1 | 500 | 300 | 200 | 0 | 500 |

A finished board needs every component. The smallest quantity in the last column determines how many complete sets are available. Adding the two shortages would overstate the number of boards at risk.

### Reproduce the review in Excel

Copy the two tables above to worksheets named `Orders` and `Shortage`, starting at A1 with headers. Use numeric quantities and full Excel dates for December 2026. Set `Orders!K2` to the review date and `Shortage!J2` to the planned 500 boards. Enter the formulas below and fill the row formulas through row 6.

| Cell | Excel formula | Purpose |
|---|---|---|
| Orders!F2 | `=D2-E2` | Outstanding units. Investigate negative balances before reporting. |
| Orders!I2 | `=IF(AND(F2>0,G2<$K$2),"Past due","")` | Flag open lines overdue at the start of the review day. |
| Shortage!C2 | `=B2*$J$2` | Convert boards to component demand. |
| Shortage!F2 | `=MAX(0,C2-D2-E2)` | Calculate shortages after firm inbound. |
| Shortage!G2 | `=QUOTIENT(D2+E2,B2)` | Count complete boards supported by each part. |
| Shortage!J3 | `=MIN(J2,G2:G6)` | Cap buildable boards at planned demand. |
| Shortage!J4 | `=J2-J3` | Count boards at risk. |

**Check the result.** J3 should show 380 and J4 should show 120. Increase microcontroller firm inbound to 120 to get 420 boards. Then increase usable connectors to 500 to get 500 boards. When a receipt posts, move units from inbound to usable stock so they are counted once.

## 3. Supplier follow-up and receiving plan

| Time on 16 Dec, IST | Owner | Action and escalation |
|---|---|---|
| 09:15 | Buyer | Request 120 units of PO 4101 by the cut-off and leave 80 for 21 Dec. Escalate to planning and sourcing by 11:00 if the supplier cannot commit. Check approved alternatives before incurring extra cost. |
| 09:30 | Receiving | Match PO 4102 to the delivery note, part revision and physical count. Inspect and post accepted quantities. Report any discrepancy before the buyer considers replacement stock. |
| 10:00 | Buyer | Obtain written confirmation for PO 4103 and reconfirm the carrier ETA for PO 4105. Alert planning if the regulator shipment slips. |
| 12:00 | Planner and buyer | Check future demand and safety stock against the 250 capacitors left after this build. Obtain requestor approval and supplier agreement before deferring PO 4104. Retain the original due date for performance reporting. |

### Supplier message for PO 4101

> Can you confirm by 11:00 IST today whether 120 of the 200 outstanding microcontrollers can reach our receiving team in time for inspection and release by 16:00 IST on 17 December? The remaining 80 can follow on 21 December. Please include the dispatch time, carrier, arrival estimate and any additional freight charge for approval.

### Order processing and supplier database checks

Before issuing a new PO, verify the approved request, part revision, supplier eligibility, price and delivery terms. For this exercise, the supplier database maps each supplier code to a single component and escalation route.

| Supplier code | Component | Escalation route |
|---|---|---|
| S01 | Microcontroller | Component buyer and sourcing lead |
| S02 | Connector | Receiving lead and component buyer |
| S03 | Relay | Component buyer |
| S04 | Capacitor | Planner and component buyer |
| S05 | Regulator | Inbound logistics and component buyer |

Copy this table to `Suppliers!A1:C6`. In `Orders!J2`, enter `=XLOOKUP(B2,Suppliers!$A$2:$A$6,Suppliers!$C$2:$C$6,"Review supplier code")` and fill down. A missing code requires verification before contact or release.

For PO changes, record the approved quantity, revised date, requestor approval and supplier acknowledgement. After receipt, reconcile the PO, receipt and invoice before referring discrepancies to accounts payable.
