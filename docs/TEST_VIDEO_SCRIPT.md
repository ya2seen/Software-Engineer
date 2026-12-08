# USQMS – Manual Test Video Script

Target length: about 8–10 minutes. Record the screen at 1280 px wide or more, and speak the TC number out loud before each step.
Every step below matches a test case marked **V** in Section 18.2 of the SRS.

## 0. Before recording

Run these in a terminal inside the `usqms` folder:

```powershell
.venv\Scripts\activate
flask --app run seed --reset
python run.py
```

Open **two browser windows** next to each other:
- Window A: a normal window, for the student.
- Window B: a private/incognito window, for staff or admin.

Two windows are needed because each one keeps its own login.
All demo accounts use the password `Password123` (from `app/seed.py`).

| Role    | E-mail                       |
|---------|------------------------------|
| Admin   | admin@usqms.edu              |
| Staff   | mona.staff@usqms.edu (Student Affairs, Registration Office) |
| Staff   | karim.staff@usqms.edu (Finance Office) |
| Student | yassin@student.usqms.edu, sara@student.usqms.edu |

Optional opening shot: run `python -m pytest` and show **42 passed**.

## 1. Authentication (Module 1)

| TC | Do this | Say / show |
|----|---------|------------|
| TC-07 | In A, before logging in, type `http://127.0.0.1:5000/student/ticket` in the address bar. | You are sent to the login page. |
| TC-03 | Log in as yassin@student.usqms.edu with the password `wrong`. | The message "Invalid e-mail or password." appears. |
| TC-01 | Log in as yassin@student.usqms.edu with `Password123`. | You land on Available services and see "Welcome". |
| TC-08 | In A, type `/admin/` in the address bar. | A 403 "Access denied" page appears. Go back. |
| TC-02 | In B, log in as mona.staff@usqms.edu. | You land on My queues. |

## 2. Student joins (Module 2)

| TC | Do this | Say / show |
|----|---------|------------|
| TC-11 | A: look at the Services page. | It shows the open services with their waiting counts. IT Help Desk is closed, so it is not listed. |
| TC-12 | A: click **Join queue** on Student Affairs. | "Ticket 001 created"; My ticket shows 001, Waiting. |
| TC-16 | A: go to Services and try to join Finance Office. | "You already have an active ticket". |
| TC-13 / TC-17 | In B, log out. Log in as sara@student.usqms.edu and join Student Affairs. | Sara gets **002** with **1 ticket ahead**. |

## 3. Staff serves (Module 3)

| TC | Do this | Say / show |
|----|---------|------------|
| TC-26 | B: log out, then log in as Mona. | Only her assigned services are listed. |
| TC-27 | B: open Student Affairs and click **Call next**. | "Now serving ticket 001". |
| TC-19 / TC-34 | Wait about 5 s **without touching window A**. | A refreshes by itself and shows the green "It is your turn!" banner. |
| TC-30 | B: click **Complete**. | "Ticket 001 marked as completed". |
| TC-31 | B: **Call next** (002), then **Skip**. | Ticket 002 is Skipped. |
| TC-29 | B: **Call next** again. | "The queue is empty". |
| TC-32 | B: log out, log in as karim.staff@usqms.edu, and open `/staff/queue/1` in the address bar. | 403, because Karim is not assigned to Student Affairs. |

## 4. Cancel a ticket (Module 2)

| TC | Do this | Say / show |
|----|---------|------------|
| TC-20 | A (Yassin): join Registration Office. On My ticket, click **Cancel ticket** and confirm. | The status becomes Cancelled. |

## 5. Administration (Modules 4 and 5)

In B, log out and log in as admin@usqms.edu.

| TC | Do this | Say / show |
|----|---------|------------|
| TC-35 | Services → **New service**. Name it "Library" and save. | "Service "Library" created." It is listed as Open. |
| TC-36 | Create another service named "student affairs". | "A service called ... already exists." |
| TC-37 | Edit Finance Office: change its description and save. | The change shows in the list. |
| TC-38 | A: join Student Affairs. B: click **Close** on Student Affairs. A: log out, log in as Sara, and refresh Services. | Student Affairs is no longer offered to new students. The Waiting count in the admin list still shows Yassin's ticket, so staff can still serve it. Then click **Open** again. |
| TC-39 | Staff → **New staff account**. Use Laila, laila@usqms.edu, `Password123`, and tick two services. | The account is created. |
| TC-40 | Create another staff member with mona.staff@usqms.edu, then one with the password `short`. | You see both validation messages. |
| TC-41 | Edit Mona: untick her services, tick Finance Office, and leave the password empty. | Mona now has only Finance Office. |
| TC-05 | Click **Deactivate** on Karim. In A, log out and try to log in as Karim. | Login is refused. |
| TC-06 | Click **Log out**, then press Back / open `/admin/`. | You are back at the login page. |

## 6. Mobile (NFR-09)

Open the browser dev tools and turn on device mode (Ctrl+Shift+M). Pick a phone size and show My ticket and the staff queue page.

End the video by naming the five modules and showing the passing test run.
