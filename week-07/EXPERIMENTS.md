# Experiments

## Experiment 1: Duplicate City Row

### My guess
I will duplicate the Dhaka row in `cities.csv`. Dhaka currently has 531 orders and BDT 365,411.25 revenue. I predict the merged report will increase from 1,104 to 1,635 rows and total revenue will increase to BDT 1,087,430.50.

### Real output
- Original rows: 1,104
- After duplicate: 1,635
- Original revenue: BDT 722,019.25
- After duplicate revenue: BDT 1,087,430.50
- Additional rows: 531
- Additional revenue: BDT 365,411.25

### Why
Duplicating the Dhaka row creates two matching city rows for every Dhaka order. Therefore, all 531 Dhaka orders appear twice after the merge, and Dhaka's revenue is counted twice. The duplicate row must be removed to restore the original result.

---

## Experiment 2: Remove No Manager Fill

### My guess
I predict that removing `fillna("No manager")` will not change the total revenue. However, orders without a matching city manager will appear as NaN in the manager column.

### Real output
- Missing manager orders: 98
- Revenue without an assigned manager: BDT 60,072.25
- Total revenue: BDT 722,019.25

Revenue per manager without fill:

- Karim: BDT 55,206.25
- Rahim: BDT 110,720.25
- Rima: BDT 62,064.75
- Shawon: BDT 365,411.25
- Tamim: BDT 68,544.50

### Why
Removing the fill operation does not remove any orders or change the total revenue. Pandas groupby excludes NaN manager values by default, so the 98 orders and their BDT 60,072.25 revenue are not displayed as a separate manager group.

---

## Experiment 3: Use UTC Instead of Dhaka Time

### My guess
I predict that total revenue will remain the same, but monthly revenue may change because some orders close to midnight UTC belong to the next calendar day in Dhaka.

### Real output
- Total revenue using UTC: BDT 722,019.25
- Total revenue using Dhaka time: BDT 722,019.25
- Orders that moved to another month: 9

Example:

- Order ID: ORD302949
- UTC timestamp: 2026-05-31 23:10:00+00:00
- Dhaka timestamp: 2026-06-01 05:10:00+06:00
- UTC month: May 2026
- Dhaka month: June 2026

### Why
UTC and Dhaka use different time zones. Orders placed near midnight UTC can belong to the next month in Dhaka time. Therefore, monthly revenue distribution changes, but total revenue remains the same because no orders are added or removed.