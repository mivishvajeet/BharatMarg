# IHMCL NH fee-plaza PDF staging

The official IHMCL July 2026 register is published at:

- Source page: https://ihmcl.co.in/nh-toll-plaza/
- PDF: https://ihmcl.co.in/wp-content/uploads/2026/07/NH-Fee-Plazas-5.pdf

Download the PDF manually from the official source, then run from `backend/`:

```bash
pip install -r requirements.txt
python -m app.etl.ihmcl_fee_plazas /path/to/NH-Fee-Plazas-5.pdf
```

Outputs are written to `data/staging/` by default:

- `ihmcl_nh_fee_plazas_raw.csv`: serial, NETC code (when present), raw wrapped text and PDF page.
- `ihmcl_nh_fee_plazas_extraction_report.json`: serial gaps, missing/duplicate codes and extraction counts.

**Safety boundary:** this is loss-aware raw-text staging, not a production import. Wrapped PDF table columns are not silently guessed into structured fields. Human/automated field parsing, reconciliation against NHAI TIS and data licensing review are required before a production load. The source PDF is not committed to this repository.
