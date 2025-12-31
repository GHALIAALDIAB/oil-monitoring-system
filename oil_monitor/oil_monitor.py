import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os
import arabic_reshaper
from bidi.algorithm import get_display

# دالة مساعدة لتصحيح النصوص العربية في الرسوم البيانية


def ar_fix(text):
    if not isinstance(text, str):  # التأكد من أن القيمة نصية
        return text
    reshaped_text = arabic_reshaper.reshape(text)
    return get_display(reshaped_text)


# قراءة البيانات
df = pd.read_csv('oil_wells_data.csv')

# تحليل شامل (الطباعة في التيرمينال لا تحتاج لتعديل عادةً)
print(f"تقرير مراقبة الآبار - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
print("="*70)
print(f"عدد الآبار الإجمالي: {len(df)}")
print(f"عدد الآبار النشطة: {len(df[df['status'] == 'نشط'])}")
total_prod = df['production_daily'].sum()
avg_prod = df['production_daily'].mean()
print(f"إجمالي الإنتاج اليومي: {total_prod:,} برميل")
print(f"متوسط الإنتاج للبئر: {avg_prod:,.0f} برميل/يوم")

# تنبيهات
low_prod = df[df['production_daily'] < 1000000]
low_press = df[df['pressure'] < 2400]
print(f"\nتنبيهات:")
if not low_prod.empty:
    print(f"- {len(low_prod)} بئر إنتاج منخفض (<1 مليون برميل)")
if not low_press.empty:
    print(f"- {len(low_press)} بئر ضغط منخفض (<2400 psi)")

# إعداد الرسوم البيانية
sns.set(style="darkgrid", font_scale=1.2)
fig, axes = plt.subplots(2, 2, figsize=(15, 10))

# 1. إنتاج حسب الحقل (تعديل الأسماء العربية)
prod_by_field = df.groupby(
    'field')['production_daily'].sum().sort_values(ascending=False)
# إصلاح أسماء الحقول في الرسم
labels_field = [ar_fix(label) for label in prod_by_field.index]
axes[0, 0].bar(labels_field, prod_by_field.values, color='green', alpha=0.8)
axes[0, 0].set_title(
    ar_fix('الإنتاج اليومي حسب الحقل (مليون برميل)'), fontweight='bold')
axes[0, 0].set_ylabel(ar_fix('الإنتاج'))
axes[0, 0].tick_params(axis='x', rotation=45)

# 2. توزيع الضغط
df['pressure'].hist(ax=axes[0, 1], bins=10, color='blue',
                    alpha=0.7, edgecolor='black')
axes[0, 1].axvline(2400, color='red', linestyle='--',
                   linewidth=2, label=ar_fix('حد أدنى (2400 psi)'))
axes[0, 1].set_title(ar_fix('توزيع ضغط الآبار'), fontweight='bold')
axes[0, 1].set_xlabel(ar_fix('الضغط (psi)'))
axes[0, 1].legend()

# 3. حالة الآبار (دائرية)
status_counts = df['status'].value_counts()
status_labels = [ar_fix(label) for label in status_counts.index]
axes[1, 0].pie(status_counts.values, labels=status_labels,
               autopct='%1.1f%%', colors=['green', 'orange'])
axes[1, 0].set_title(ar_fix('حالة الآبار'), fontweight='bold')

# 4. أعلى 5 آبار
top_wells = df.nlargest(5, 'production_daily')
well_names = [ar_fix(name) for name in top_wells['well_name']]
axes[1, 1].barh(well_names, top_wells['production_daily'], color='gold')
axes[1, 1].set_title(ar_fix('أعلى 5 آبار إنتاجًا'), fontweight='bold')
axes[1, 1].set_xlabel(ar_fix('الإنتاج (برميل/يوم)'))

plt.tight_layout()
# حفظ وحذف المساحات الزائدة
plt.savefig('تقرير_الآبار_اليومي.pdf', dpi=300, bbox_inches='tight')
plt.show()

# تصدير تقارير (CSV يدعم العربية بـ utf-8-sig)
df.to_csv('تقرير_كامل.csv', index=False, encoding='utf-8-sig')
df[df['production_daily'] < 1000000].to_excel(
    'تنبيهات_الإنتاج_المنخفض.xlsx', index=False)

print(f"\nتم تصدير التقارير بنجاح.")
