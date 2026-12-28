# Planted defects: the answer key

> Reading this spoils the fixture: a reviewer or an analyst that has seen it cannot be scored on it.

Each defect is one change inside one line of [`tool-library.md`](tool-library.md). "Matched" names the group in `analysis/compared.json`, counted from 1 in the list `analyst-1`, that the author of Diffract accepted as the same defect.

| Seed | Line | Level | It said | It says now | Why that is wrong | Matched |
|---|---|---|---|---|---|---|
| S1 | 21 | easy | standard time in Section 5 | standard time in Section 4 | Section 4 is Roles and powers and contains no loan periods; the standard periods are in the Section 5 table and are used in Rule 8.2. | G31 |
| S2 | 31 | easy | adult $30, | adult $35, | Rule 3.1 would then charge adult membership $35 while the Fee schedule in Section 6 still says $30 adult. | G2 |
| S3 | 50 | medium | cannot approve extensions, waive fees | can approve extensions, waive fees | It gives the Duty Volunteer powers that Rules 4.1 and 7.6 assign only to the Coordinator and that the very next line and Rule 7.1 deny. | G29, and G6 with G72 in one run |
| S4 | 62 | hard | \| 3 \| 3 days \| | \| 3 \| 4 days \| | Changing Class B to 4 days contradicts Rule 7.6 (B gets 1 extra day, half of 3 rounded down) and the worked examples that compute Class B as 3 days. | G23 |
| S5 | 77 | easy | total $280; 25 percent is $70 | total $290; 25 percent is $70 | $40 + $60 + $180 is $280, not $290, and 25 percent of $290 is not $70; Case 11.1 repeats the correct $280/$70 calculation. | G18 |
| S6 | 90 | medium | $5 per item per late day | $10 per item per late day | The Fee schedule would charge $10 for Class B/C late days while the Section 5 table and both worked examples charge $5. | G25 |
| S7 | 108 | hard | and D gets none | and D gets up to 1 extra day | Class D has a 1-day period, so half rounded down is 0; Rule 7.6's own A/B/C examples leave D with no extension. | G48 |
| S8 | 125 | medium | calendar day after the grace deadline | calendar day after the due date | Definitions 2.5-2.6 and the worked examples all make late days begin after grace, not after the due date. | G10 |
| S9 | 145 | hard | but may not borrow | and may borrow | Definition 2.9 good standing excludes an active suspension, and Rule 9.4 says a suspended member may not borrow until paid and reinstated. | G50 |
| S10 | 170 | medium | inside grace | after grace | Line 169 sets grace to Tuesday 18 March at 20:00, so a 19:00 return is inside grace, not after it, and cannot have no late fee. | G24 |
