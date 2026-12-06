# Live demo: setting up the Google Cloud Windows VM

These steps set up a Windows VM that runs the live demo (`python -m live_demo.main`) by
itself every trading week. Once set up:

1. The VM starts every Monday at 06:15 Malaysia time and stops every Saturday at 06:30.
2. Windows logs in by itself.
3. Task Scheduler starts `live_demo\run_live.bat`.
4. After a 60 s wait the program connects to the Tickmill demo, warms up on the last month
   of candles and takes over any orders and positions it left on MT5 the week before.
5. It then trades every M15 candle until the VM stops.

The times fit the market. Gold opens at 01:00 server time on Monday, which is 07:00
Malaysia time in winter, and closes at 23:59 server time on Friday, which is 05:59 Saturday
Malaysia time. The VM's own Windows time zone does not matter: the program works in UTC and
in MT5 server time.

You need:
- the Google Cloud project, with billing on;
- the GitHub login for `LouisHwa/SMC_System` (a private repo);
- the three `.env` values from your laptop;
- the Tickmill demo login.

---

## Part A: Create the VM (Google Cloud console)

1. Open **Compute Engine > VM instances > Create instance**.
   - Name: e.g. `smc-live`.
   - Under **OS and storage**, click **Change**, open the **Public images** tab and choose:
     - Operating system: **Windows Server**
     - Version: **Windows Server 2022 Datacenter**
2. Set where it runs and how big it is:
   - Region: **asia-southeast1 (Singapore)**. Any zone in that region is fine; note which
     one you pick.
   - Machine configuration: series **E2**, machine type **e2-standard-2** (2 vCPU, 8 GB memory).
3. Still under **OS and storage**, set the boot disk:
   - Type: **Balanced persistent disk**
   - Size: **50 GB**
   - Click **Select**.
4. Click **Create**.

   Cost: the Windows licence adds about **USD 0.05 per vCPU per hour** (about USD 0.10 an hour
   for 2 vCPUs) on top of the machine. You only pay for the machine and licence while the VM
   is running. The disk is charged all the time.

## Part B: Secure Remote Desktop

5. Allow Remote Desktop from your own IP only:
   - Find your laptop's public IP, e.g. search "what is my IP".
   - Open **VPC network > Firewall** and click the rule **default-allow-rdp**, then **Edit**.
   - Replace **Source IPv4 ranges** (`0.0.0.0/0`) with your own IP followed by `/32`,
     e.g. `203.0.113.25/32`.
   - Click **Save**.
   - If your home IP changes later, Remote Desktop stops connecting. Edit this rule again.
6. Set the Windows login:
   - Open **Compute Engine > VM instances** and click the VM's name.
   - Under **Remote access**, choose **Set Windows password**, enter a username (e.g.
     `smc`) and click **Set**.
   - Copy the password shown and save the username and password, e.g. in your password
     manager. The password is shown only once.
7. Connect from your laptop:
   - Note the VM's **External IP** on the VM instances page.
   - Open **Remote Desktop Connection** (`mstsc`), enter that IP and click **Connect**.
   - Log in with the username and password from step 6.
   - Accept the certificate warning.

## Part C: Install the software (inside the VM, over Remote Desktop)

8. **Git for Windows**:
   - Download it from https://git-scm.com/download/win and install with the default
     options.
   - The repo is private: on the first `git clone` a browser window opens to sign in to
     GitHub. Sign in and authorise Git Credential Manager.
9. **Python 3.12.0, 64-bit: exactly the version on the laptop**, so that the pinned packages
   (`torch==2.15.0+cpu` and the rest of `requirements.txt`) install the same builds as on the
   laptop. Don't install a newer 3.12.x or 3.13.
   - Download page: https://www.python.org/downloads/release/python-3120/. Choose
     **Windows installer (64-bit)**.
   - On the installer's first screen, tick **Add python.exe to PATH**, then
     **Install Now**.
   - Open a new **PowerShell** window and check:
     ```powershell
     python --version        # must print: Python 3.12.0
     ```
10. Get the code and its packages in PowerShell:
    ```powershell
    cd $HOME
    git clone https://github.com/LouisHwa/SMC_System.git
    cd SMC_System
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    ```
    - If `activate` is blocked with "running scripts is disabled", run this once, then
      `activate` again:
      ```powershell
      Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
      ```
    - `requirements.txt` already points pip at the PyTorch CPU index. The install takes a
      few minutes.
    - The repo is now at `C:\Users\<username>\SMC_System`. Later steps call this the
      **repo folder**.
11. Create `.env` by hand. It is not in git and must never be committed or shared.
    - Open Notepad and type the same three lines as in the laptop's `.env` (no quotes, no
      spaces around `=`):
      ```
      TICKMILL_DEMO_ID=...
      TICKMILL_DEMO_PASSWORD=...
      TICKMILL_DEMO_SERVER=...
      ```
    - Choose **File > Save As**, go to the repo folder, set **Save as type** to
      **All files (\*.\*)** and use the file name `.env`.
    - Check that it was not saved as `.env.txt`:
      ```powershell
      Get-ChildItem -Force .env    # must list .env
      ```

## Part D: MT5

12. Install the Tickmill MetaTrader 5 terminal:
    - Download it from Tickmill's platform page or your Tickmill client area and install
      with the default options.
    - Open it and choose **File > Login to Trade Account**.
    - Enter the demo login, password and server (the same as `.env`). Tick
      **Save password**, then click **OK**.
    - Check that the bottom-right corner shows a connection (a ping time, not
      "No connection").
13. Turn on algorithmic trading:
    - Choose **Tools > Options > Expert Advisors** and tick **Allow algorithmic trading**,
      then click **OK**.
    - The **Algo Trading** button on the toolbar must be **green**.
    - Without this, MT5 refuses every order from Python (each one is logged as
      `order_rejected`).
14. Check the connection from Python in PowerShell, in the repo folder with `.venv` active:
    ```powershell
    python -m live_demo.checks.live_check
    ```
    - It must end with PASS. It writes `live_demo\reports\live_check_report.md`.
    - On a trading day you can also run the order test. It places one 0.01 lot sell limit
      far from the price, checks it on MT5 and deletes it. It then opens a 0.01 lot market buy,
      checks it and its deals, and closes it:
      ```powershell
      python -m live_demo.checks.order_test
      ```
      It must end with PASS (8 of 8 steps).
    - `live_demo\live_params.py` must say `MODE = "live"`. It does in the repo; `"paper"`
      sends no orders.

## Part E: Make it start by itself

15. Auto-login with **Sysinternals Autologon**:
    - Download it from https://learn.microsoft.com/sysinternals/downloads/autologon and
      unzip it.
    - Run `Autologon64.exe`. Enter the username and password from step 6 (Domain: leave
      the computer name), then click **Enable**.
    - Windows now logs in by itself at every start, so the logon task in step 16 runs.
      Autologon stores the password encrypted.
16. Create the task in **Task Scheduler** (Start menu > Task Scheduler > **Create Task...**,
    not "Create Basic Task"):
    - **General** tab:
      - Name: `SMC live demo`.
      - Select **Run only when user is logged on**. The program needs the logged-in desktop
        session, where the MT5 terminal runs.
    - **Triggers** tab:
      - Click **New...** and set **Begin the task: At log on**, **Specific user**: your user.
      - Click **OK**.
    - **Actions** tab: click **New...**, choose **Start a program** and set:
      - Program/script: `C:\Users\<username>\SMC_System\live_demo\run_live.bat`
      - Start in: `C:\Users\<username>\SMC_System`, the repo folder, with no quotes and no
        trailing `\`.
      - Click **OK**.
    - **Conditions** tab: untick **Start the task only if the computer is on AC power**.
    - **Settings** tab:
      - **Untick** "Stop the task if it runs longer than 3 days".
      - **Tick** "If the task fails, restart every **5 minutes**". Set "Attempt to restart up
        to" to e.g. **10** times.
      - "If the task is already running": **Do not start a new instance**.
    - Click **OK**.
    - To test it, right-click the task, choose **Run**, and check the following:
      - A console window opens.
      - After about 60 s the program logs `startup`, `warm_up_done` and `go_live`.
      - The log is also written to `live_demo\logs\live.log`.

    What restarts what:
    - Task Scheduler's restart setting only acts when the task cannot be started.
    - If the program itself stops with an error, `run_live.bat` starts it again 5 minutes
      later and notes it in `live_demo\logs\run_live.log`.
    - After any restart the program warms up again and takes over its orders and positions
      on MT5 (`mt5_recovered`).
17. Leaving the VM:
    - Close Remote Desktop with the **X** on its title bar. Never use **Sign out**: signing
      out ends the session and with it the program and the MT5 terminal.
    - Don't close the program's console window either: that stops the program.
18. Pause Windows Update for the demo weeks, so that a restart does not interrupt a week:
    - Choose **Settings > Windows Update > Advanced options > Pause updates**.
    - If that option is missing, run `sconfig` in an administrator PowerShell, choose
      **5) Update setting** and set it to **Manual**.
    - Turn updates back on after the demo.

## Part F: The weekly schedule

19. Let Compute Engine start and stop the VM:
    - Open **IAM & Admin > IAM** and tick **Include Google-provided role grants** (top
      right of the list).
    - Find the service account `service-<project number>@compute-system.iam.gserviceaccount.com`.
      The project number is on the console's project **Dashboard**.
    - Click its pencil (Edit principal), **Add another role**: **Compute Instance Admin (v1)**,
      then **Save**.
    - Without this role the schedule cannot start or stop the VM.
20. Create the schedule: **Compute Engine > VM instances > Instance schedules** tab >
    **Create schedule**.
    - Name: e.g. `smc-week`.
    - Region: **asia-southeast1**, the same region as the VM.
    - Time zone: **Asia/Kuala_Lumpur**.
    - Start: **Repeat weekly / custom** with cron `15 6 * * 1` (Monday 06:15).
    - Stop: cron `30 6 * * 6` (Saturday 06:30).
    - Click **Submit**.
21. Attach the VM. This only works once the VM exists:
    - Open the schedule and choose **Add instances to schedule**.
    - Tick the VM and click **Add**.
    - Google may start or stop a scheduled VM up to about 15 minutes after the set time.

Checking the times against the server clock (UTC+2 in winter, UTC+3 from 14 Mar 2027):
- **Monday start**: 06:15 Malaysia time is 00:15 server time in winter. With the 15-minute
  allowance, the 60 s wait and the warm-up, the program is live before the 01:00 open.
- **Summer** (from 14 Mar 2027): 06:15 Malaysia time is 01:15 server time. The first
  candles of Monday are then caught up by the warm-up but not traded.
- **Saturday stop**: 06:30 Malaysia time is 00:30 server time on Saturday in winter, after
  Friday's close.

---

## Each week

- Nothing to do. To look in, connect with Remote Desktop and read `live_demo\logs\live.log`
  (one line per event) or `events.jsonl`. Leave with the X.
- Orders and positions left open on Friday stay on MT5 over the weekend with their SL and
  TP. On Monday the program takes them over after the warm-up.

## Changing the code on the VM

1. Close the program's console window.
2. In PowerShell, in the repo folder:
   ```powershell
   git pull
   ```
   Then, if `requirements.txt` changed, run this with `.venv` active:
   ```powershell
   pip install -r requirements.txt
   ```
3. In Task Scheduler, right-click **SMC live demo** and choose **Run**.
