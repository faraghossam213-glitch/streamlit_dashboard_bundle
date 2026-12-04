تشغيل لوحة متابعة الاشتراكات والمدفوعات

1) فك ضغط الحزمة إلى مجلد.
2) افتح PowerShell داخل المجلد.
3) نفّذ:
   python -m pip install -r requirements.txt
   streamlit run app.py
4) افتح الرابط المحلي الذي سيظهر في الطرفية (غالباً http://localhost:8501).

محتوى الحزمة:
- app.py: تطبيق Streamlit
- demo_payments.csv: عينة مدفوعات افتراضية
- demo_services.csv: عينة خدمات ودومينات افتراضية
- requirements.txt: المكتبات المطلوبة

كل البيانات تجريبية وليست سجلات شركة حقيقية.
