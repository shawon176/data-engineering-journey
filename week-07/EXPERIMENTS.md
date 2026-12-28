# Experiments

## Experiment 1: Duplicate City Row

### My guess
I will duplicate the Dhaka row in `cities.csv`. Dhaka currently has 531 orders and BDT 365,411.25 revenue. I predict the merged report will increase from 1,104 to 1,635 rows and total revenue will increase to BDT 1,087,430.50.

### Real output
- Expected rows: 1,635
- Expected revenue: BDT 1,087,430.50
- Actual rows: [Add actual output]
- Actual revenue: [Add actual output]

### Why
Duplicating Dhaka creates two matching city rows for every Dhaka order. Therefore, those orders appear twice after the merge and their revenue is counted twice.

---

## Experiment 2: Remove No Manager Fill

### My guess
I predict that removing `fillna("No manager")` will not change the total revenue. However, orders without a matching city manager will appear as NaN in the manager column.

### Real output
- Revenue with No manager: BDT 60,072.25
- Total revenue: BDT 722,019.25
- Actual output: [Add output]

### Why
Missing manager values do not remove orders from the report. Pandas groupby normally excludes NaN groups, so the revenue without a manager will not appear as a separate manager group.

---

## Experiment 3: Use UTC Instead of Dhaka Time

### My guess
I predict that total revenue will remain the same, but monthly revenue may change because some orders close to midnight UTC belong to the next calendar day in Dhaka.

### Real output
- Total revenue: BDT 722,019.25
- Actual monthly revenue: [Add output]
- Order ID that moved month: [Add order ID]
- UTC timestamp: [Add timestamp]
- Dhaka timestamp: [Add timestamp]

### Why
UTC and Dhaka use different time zones. An order placed near midnight can belong to different months depending on which timezone is used to extract the month. The total revenue remains unchanged because no orders are added or removed.