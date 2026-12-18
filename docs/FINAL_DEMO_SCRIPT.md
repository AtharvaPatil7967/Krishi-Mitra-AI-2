# Final demonstration script

Allow about ten minutes. Start the rehearsal in an interactive PowerShell terminal from the project root. Allow time for preflight before beginning the presentation.

```powershell
.local/stage13-final/Scripts/python.exe deploy/rehearse.py be3055dd11f741e68138f78aa4a6f308 --hold
```

Open [the loopback dashboard](http://127.0.0.1:18130) after the hold prompt appears. Keep the terminal available. Press Enter there after the demonstration and wait for PostgreSQL to report that it stopped. Use the [handover guide](DEVELOPER_HANDOVER.md) if the interpreter, approved backup, browser or assets are missing.

| Time | Action and explanation |
|---|---|
| 0:00–0:45 | Open Overview, confirm Backend connected and show the six workspaces. State the local research scope. |
| 0:45–1:45 | In Mandi Prices choose Tomato and Pune, set To date to 4 November 2025 and select View prices. Read a displayed value, its date and source link. |
| 1:45–2:50 | Choose Tomato / Pune (Pimpri) / local / FAQ, one calendar day, origin 6 October 2024. Replay returns **INR 3,750/q** for 7 October. The archived actual is **INR 3,500/q**. Display both dates and the missing uncertainty interval. |
| 2:50–4:00 | Load the first approved held-out image referenced by the active vision metadata in your private artifact set. Use its recorded crop. Show whatever screening or abstention actually appears. State 91.86% internal on 344 and 40.91% external on 44. |
| 4:00–5:10 | Choose Pune, tomato and flowering, then Check weather. Show provider retrieval time, the hourly forecast and the threshold explanation. Describe any unavailable or insufficient result as displayed. |
| 5:10–6:20 | In manual Selling enter 100 quintals, seven storage days, INR 2,000/q now and 2,200/q later, 5% loss, INR 10,000 storage, INR 4,000/5,000 transport and zero other costs. Show INR 196,000 now, INR 194,000 later and INR 2,221.05/q break-even. Discuss sensitivity using the hypothetical inputs. |
| 6:20–7:25 | Search Knowledge for “potato irrigation” and inspect a returned excerpt and source. Then find PM-KISAN and show the official reference and verification date. |
| 7:25–8:45 | Ask “What is the tomato price?”, answer “Pune”, then ask “What about onion?” Show the clarification and independent dated evidence cards. Describe deterministic local tools and unverified hosted evaluation. |
| 8:45–10:00 | Open the operator report separately using the dashboard guide. Show internal/external metrics and traceable checksums. Close with the local readiness decision, field accuracy limits and blocked staging/public releases. |

## Provider or network fallback

The automated rehearsal requires a real weather call, so an upstream outage can stop it before the hold screen. If the rehearsal is already running, show the actual unavailable state and retry once. If startup exits, use an already configured developer instance with the documented loopback commands, or use the private offline evaluation dashboard and the explicitly dated historical verification recorded in the [staging report](STAGING_VERIFICATION.md). Describe prior results with their dates. Keep prerecorded evidence labeled and skip any failed live segment. [Deployment runbook](DEPLOYMENT_RUNBOOK.md) · [Offline evaluation guide](EVALUATION_DASHBOARD_GUIDE.md)
