# Stage 7 selling simulator architecture

The React panel submits explicit assumptions to FastAPI. The request schema selects Manual What-If or Historical Replay by mode. The service resolves prices and then calls a pure Python Decimal calculator. The UI presents the resulting amounts and source metadata.

- Manual mode accepts produce and market names, an assumed start date, both prices, storage duration, quantity, loss and costs. It has zero database or model dependencies.
- Historical mode reads the replay catalogue from the integrity-checked Stage 4 registry. It uses the existing forecast service to enforce the exact commodity, mandi, variety, grade, horizon and held-out origin. The storage duration must equal the forecast horizon.
- The forecast service returns its original response and the exact origin row from the checksum-verified snapshot internally. The selling service reads the matching PostgreSQL observation by UUID and checks the date, identity, price and source metadata before combining it with the prediction. Missing data returns 404. An inconsistent row returns 409. No alternative row is selected.
- The returned forecast carries the model version, evaluation ID, forecast ID, held-out metrics and the archived source. Historical target prices play no role in the net proceeds calculation. The catalogue lists eligible combinations and origins, and submission still rechecks artifact integrity and database availability.

The simulator is stateless. Its response UUID identifies the calculation for that request. The service does not persist user inputs or require a database migration. The earlier Stage 2 compare stub keeps its existing contract. The implemented workflow uses the selling endpoints documented in API_CONTRACTS.md.

