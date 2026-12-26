# Lessons from past projects: payroll

**Coverage:** almost none. The project conversations searched for this skill contain no payroll load, run, balance
conversion or payroll query. The leads below come from worker extracts that touch payroll. Everything else in this skill
rests on Oracle's documentation, or is ordinary practice for payroll data.

**[reported]** means someone stated it and nobody proved it. Treat both as leads to check.

1. In UltiPro, `EecPayGroup` on `EmpComp` was marked as the source for the Fusion payroll, and `EecPayPeriod` as the source
   for frequency. Neither mapping was loaded. [reported]

2. Whether a terminated worker's assignment gets an inactive status that payroll still processes, or one it doesn't, is
   the payroll team's decision. Worker files went out with `INACTIVE_NO_PROCESS` on every termination and a request for
   payroll to confirm. Ask before the worker load: workers owed a final payment need the other status. [reported]

When a project teaches something here, add it with what was seen, so the next person knows how far to trust it.
