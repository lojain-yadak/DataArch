# Fixed Matplotlib Charts

الخطأ السابق كان بسبب أن ملف `dim_date.csv` عندك يحتوي غالبًا على:
- `year_number`
- `month_number`

وليس:
- `year`
- `month`

هذه النسخة تدعم الاسمين.

## طريقة التشغيل

ضع `generate_charts.py` داخل نفس فولدر المشروع الذي يحتوي على `output_dw_real`.

ثم شغل:

```powershell
python generate_charts.py
```

سيتم إنشاء/تحديث فولدر `charts`.
