# Farmer workflow design

## Phase H baseline audit

The immutable Phase H package has seven lazy feature panels. The existing home lists tools and tests the connection. It does not show session-owned crop or season information. Desktop exposes all feature names, and mobile puts all destinations in one select. Switching pages preserves previously visited panels, but home, assistant and market have no shared owned crop selection. The farm form already supports a five-step setup and skips the crop. Changing a selected farm resets the dependent plot and crop. Critical amounts use Decimal services and have evidence boundaries worth preserving.

| Representative entry | Baseline navigation actions | Starting point and endpoint |
|---|---:|---|
| Register and create farm | 2 | Home, My Farm, Create an account. Form completion continues through existing account, profile and farm saves. |
| Select crop context | 3 | Home, My Farm, select farm, select plot. The resulting list includes crop-cycle actions. |
| Open expense or harvest editor | 5 | Start at home, enter My Farm, choose farm, choose plot, open crop finance, choose financial task. |
| Open crop profitability | 2 | Home, My Farm, open manual crop and budget planner. |
| Open irrigation planner | 3 | Home, Weather, open weather and water workspace, select Water planner. |
| Open private observations | 5 | Home, My Farm, choose farm, choose plot, open crop weather and water, select Crop observations. |
| Open market filters | 1 | Home, Mandi prices. Exact crop, market, date, variety and grade remain separate inputs. |
| Open general farm review | 2 | Home, Agricultural assistant, open Farm Action Center. |

These are walkthrough counts for navigation, excluding text entry and submit actions. The redesigned comparisons use the same definitions. Existing paper terms such as quintal and break-even needed inline help. Repeated generic archive, replay and risk language needed better placement beside the relevant inputs. Phase H already had a historical market label, provider-disabled weather state, research-only vision, private photos, cancellation and partial review. Phase I preserves those constraints.


## Phase I matched walkthrough

The estimate below starts from the Home screen and uses a signed-in synthetic owner with one farm, one plot and one active crop cycle where private records are required. The crop cycle is initially unselected. Clicks and native selection changes count as one action. Form entry and backend latency remain separate.

| Task endpoint | Phase H | Phase I | New path |
|---|---:|---:|---|
| Expense editor | 5 | 2 | Select crop cycle and choose Add expense |
| Harvest editor | 5 | 2 | Select crop cycle and choose Record harvest |
| Finance summary | 4 | 2 | Select crop cycle and choose Review finances |
| Crop observation history | 5 | 2 | Select crop cycle and choose Crop observations |
| Manual crop planner | 2 | 1 | Choose Plan crops on Home |
| Water planner | 3 | 2 | Choose Plan water on Home then Plan water in Weather |
| Mandi filters | 1 | 1 | Choose Compare mandi prices |
| Account registration form | 2 | 2 | Open My Farm and choose Create an account |

The interactive browser regression exercises the selected-cycle shortcut, moves between live routes and checks the preserved private record paths. These counts describe the interface as built. No usability score or claim about farmer speed follows from them.
