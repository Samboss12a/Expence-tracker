# Smart Expense Tracker

On Windows, double-click `Setup.bat` once, then double-click `Run Tracker.bat` whenever you want to use the app. The launcher asks for your SenseNova API key without displaying it; leave it blank to use the app without the chatbot. The key is held only in the launcher process and is not saved to a file. Keep the launcher window open while using the app.

Run `python -m pip install -r requirements.txt` once, then run `python server.py` in this folder and open http://127.0.0.1:8765 in a browser. Keep the terminal open while using the tracker and press Ctrl+C to stop it. Python stores data, including the optional profile, in `tracker.sqlite3` in this folder. On first use it imports an existing `tracker-data.json` without deleting it. Use Export backup regularly; exports include profile details. Import replaces current data after confirmation, and older backups without a profile remain supported. Currency selection changes display only, without conversion.

Run calculation tests with `node test-core.js`.

## AI spending assistant

Set the SenseNova API key in the PowerShell session before starting the server:

```powershell
$env:SENSENOVA_API_KEY = 'paste-your-key-here'
python server.py
```

Keep the key private and do not commit it or send it to anyone. The default model is `sensenova-6.8-flash-lite`; set `SENSENOVA_MODEL` in the environment if your account uses a different compatible model. Each chat request sends the selected month, currency, income, total expenses, expense totals by category, monthly budget, and recent chat messages to SenseNova. It does not send individual transaction descriptions. Conversation history remains in the current browser tab and clears on refresh. Check your provider's current quota and pricing.
