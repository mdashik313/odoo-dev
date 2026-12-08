# Equipment Rental — পর্ব ১: প্রজেক্টের কাঠামো, Odoo-র ভিত্তি ও Python মডেল

**প্রযোজ্য সংস্করণ:** Odoo 18.0  
**পাঠক:** Python-এর মৌলিক ধারণা আছে, কিন্তু Odoo-তে নতুন এমন ডেভেলপার  
**পর্যালোচিত সোর্স:** `custom_addons/equipment_rental`

এই গাইডে প্রজেক্টে যা বাস্তবায়িত আছে, শুধু সেটাই ব্যাখ্যা করা হয়েছে। উদাহরণের কোড ও UI লেবেল সোর্সের সঙ্গে মেলানোর জন্য অপরিবর্তিত রাখা হয়েছে।

## ১. মডিউলটি কী করে

এই মডিউল Odoo-তে সরঞ্জাম ভাড়ার সুবিধা যোগ করে। একটি ভাড়ার রেকর্ডে ব্যবহারকারী দিতে পারেন:

- গ্রাহক ও সরঞ্জাম হিসেবে ব্যবহৃত পণ্য;
- ঐচ্ছিক Sales কোটেশন;
- শুরুর ও শেষের তারিখ;
- সরঞ্জামের সংখ্যা ও প্রতি ইউনিটের দৈনিক ভাড়া;
- কোম্পানি ও নোট। মুদ্রা আসে নির্বাচিত কোম্পানি থেকে।

Odoo ভাড়ার দিনসংখ্যা ও মোট খরচ হিসাব করে। সাধারণ কার্যপ্রবাহ হলো `Draft → Confirmed → Returned` (খসড়া → নিশ্চিত → ফেরত)। খসড়া বা নিশ্চিত ভাড়া বাতিল করা যায়। ফেরত দেওয়া বা বাতিল ভাড়া আবার খসড়ায় নেওয়া যায়।

Sales কোটেশনের সঙ্গে সংযোগের জন্য দেখুন [পর্ব ২](02_views_menus_and_sales_integration.bn.md); PDF চুক্তি ও ব্যবহারিক ধাপের জন্য দেখুন [পর্ব ৩](03_security_reports_and_practical_walkthrough.bn.md)।

### কোন কাজের জন্য এই মডিউল?

ধরুন, একটি প্রতিষ্ঠান ২–৪ ডিসেম্বরের জন্য দুইটি জেনারেটর ভাড়া দিচ্ছে। Sales কোটেশন গ্রাহককে দেওয়া প্রস্তাবের রেকর্ড, কিন্তু ভাড়ার নিজস্ব প্রশ্নও আছে: কত দিনের ভাড়া, কয়টি সরঞ্জাম, ভাড়া নিশ্চিত হয়েছে কি, আর সরঞ্জাম ফেরত এসেছে কি? `equipment.rental` আলাদা রেকর্ডে এই তথ্য রাখে। ফলে কোটেশন ছাড়াও ভাড়া নথিভুক্ত করা যায়, আর কোটেশন থাকলে সেটি থেকেই সংশ্লিষ্ট ভাড়াগুলো পাওয়া যায়। এখানে `Returned` ভাড়ার কাজ শেষ হয়েছে বলে চিহ্নিত করে; এটি স্টকে সরঞ্জাম ফেরত নেওয়ার লেনদেন নয়।

### প্রজেক্টে যা নেই

এখানে কাস্টম JavaScript, OWL কম্পোনেন্ট, HTTP কন্ট্রোলার, ওয়েবসাইট পেজ বা REST API নেই। Odoo-র নিজস্ব ওয়েব ক্লায়েন্ট XML ভিউ থেকে ইন্টারফেস দেখায়। ব্যবসায়িক নিয়ম Python ORM মেথডে থাকে, আর PDF হলো QWeb রিপোর্ট। XML ইন্টারফেস ও কনফিগারেশন বর্ণনা করে, Python নিয়ম চালায় এবং Odoo ব্রাউজার, সার্ভার ও ডেটাবেসকে যুক্ত করে।

## ২. Odoo কীভাবে মডিউল লোড করে

Odoo অ্যাড-অন হলো ম্যানিফেস্টসহ একটি Python প্যাকেজ। Odoo ফোল্ডারটি খুঁজে ম্যানিফেস্ট পড়ে, Python ফাইল ইমপোর্ট করে এবং XML/CSV ডেটা লোড করে। নিচের চিত্রটি এই প্রক্রিয়ার সরল রূপ:

```text
Odoo সার্ভার চালু হয় / মডিউল ইনস্টল বা আপগ্রেড হয়
                      ↓
             ম্যানিফেস্ট পড়া হয়
               ↙              ↘
      Python প্যাকেজ ইমপোর্ট    XML / CSV ডেটা লোড
               ↓                      ↓
      রেজিস্ট্রিতে মডেল যোগ      মেনু, ভিউ, গ্রুপ, অনুমতি
               ↓                ও রিপোর্ট তৈরি হয়
      ORM মডেলকে ডেটাবেস টেবিলের সঙ্গে মেলায়
```

ম্যানিফেস্টে ফাইলের ক্রম গুরুত্বপূর্ণ। যেমন, মেনু কোনো অ্যাকশনকে রেফার করলে মেনু লোডের আগেই অ্যাকশনটি তৈরি থাকতে হবে।

## ৩. ফোল্ডার ও ফাইলের মানচিত্র

```text
equipment_rental/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── equipment_rental.py
│   └── sale_order.py
├── security/
│   ├── equipment_rental_security.xml
│   └── ir.model.access.csv
├── views/
│   ├── equipment_rental_views.xml
│   ├── equipment_rental_menus.xml
│   └── sale_order_views.xml
└── report/
    ├── equipment_rental_report.xml
    └── equipment_rental_templates.xml
```

- `__init__.py` ফাইলগুলো Python-কে বলে কোন সাবমডিউল ইমপোর্ট করতে হবে।
- `__manifest__.py` অ্যাড-অনের বিবরণ ও ডেটা ফাইলের তালিকা দেয়।
- `models/`-এ মডেল, ফিল্ড ও ব্যবসায়িক নিয়ম নির্ধারণকারী Python ক্লাস আছে।
- `security/`-এ গ্রুপ, রেকর্ড রুল এবং মডেল-স্তরের পড়া, তৈরি, সম্পাদনা ও মুছে ফেলার অনুমতি (CRUD) আছে।
- `views/`-এ তালিকা ও ফর্ম, অ্যাকশন, মেনু এবং Sales ফর্মের ইনহেরিটেড ভিউ আছে।
- `report/`-এ PDF রিপোর্ট অ্যাকশন, পেজ ফরম্যাট ও QWeb টেমপ্লেট আছে।

ZIP-এ `models/__pycache__` থাকলে সেটি Python-এর তৈরি কম্পাইল করা ক্যাশ; এটি লেখকের সোর্স নয় এবং আলাদা করে ইমপোর্ট করতে হয় না।

## ৪. মডিউলের মূল `__init__.py`

```python
from . import models
```

`from ... import ...` সাধারণ Python সিনট্যাক্স। একটি ডট মানে বর্তমান প্যাকেজ; `models` হলো তার `models/` সাবপ্যাকেজ। এই লাইনটি `models/__init__.py` চালায়। এটি Odoo ফিল্ড বা ORM কমান্ড নয়। ইমপোর্টটি না থাকলে মডেল ফাইলগুলো লোড না-ও হতে পারে এবং Odoo সেগুলোর মডেল রেজিস্টার করতে পারবে না।

## ৫. `__manifest__.py` — মেটাডেটা ও লোডের নির্দেশনা

ম্যানিফেস্টটি একটি Python ডিকশনারি। Odoo এটি থেকে অ্যাড-অনের নাম, নির্ভরতা ও ডেটা ফাইলের তালিকা পড়ে।

```python
{
    "name": "Equipment Rental",
    "version": "18.0.1.0.0",
    "category": "Services",
    "summary": "Manage equipment rental requests",
    "author": "Your Company",
    "license": "LGPL-3",
    "depends": ["base", "product", "sale"],
    "data": [
        "security/equipment_rental_security.xml",
        "security/ir.model.access.csv",
        "views/equipment_rental_views.xml",
        "views/sale_order_views.xml",
        "report/equipment_rental_templates.xml",
        "report/equipment_rental_report.xml",
        "views/equipment_rental_menus.xml",
    ],
    "application": True,
    "installable": True,
}
```

- `{` ও `}` একটি ডিকশনারি তৈরি করে। কী-গুলো স্ট্রিং, মানগুলো Python-এর বিভিন্ন ধরনের মান।
- `name` Odoo-তে দেখানো নাম। `version`-এর `18.0` অংশ লক্ষ্য Odoo সংস্করণ; বাকিটা অ্যাড-অনের নিজস্ব সংস্করণ।
- `category` Apps-এ বিভাগ নির্ধারণ করে। `summary` সংক্ষিপ্ত বিবরণ। `author`-এর `Your Company` একটি নমুনা নাম; প্রয়োজনে প্রকৃত লেখক বা প্রতিষ্ঠানের নাম দিন। `license`-এর `LGPL-3` লাইসেন্সের পরিচয়, কোনো Python নির্দেশনা নয়।
- `depends`-এর মডিউলগুলো আগে ইনস্টল হতে হয়। `base` মূল ফ্রেমওয়ার্ক, কনট্যাক্ট ও কোম্পানি দেয়; `product` থেকে `product.product` আসে; `sale` থেকে কোটেশন, অর্ডার ও Sales ফর্ম আসে।
- `data`-র পাথগুলো মডিউল ফোল্ডারের সাপেক্ষে। Odoo তালিকার ক্রমে ফাইলগুলো লোড করে:
  1. সিকিউরিটি XML বিভাগ, গ্রুপ ও রেকর্ড রুল তৈরি করে।
  2. CSV মডেল-স্তরের অনুমতি তৈরি করে।
  3. ভাড়ার ভিউ XML তালিকা, ফর্ম ও উইন্ডো অ্যাকশন তৈরি করে।
  4. Sales ভিউ XML মূল Sales ফর্ম প্রসারিত করে।
  5. QWeb টেমপ্লেট লোড হয়।
  6. রিপোর্ট XML পেপার ফরম্যাট এবং টেমপ্লেটটি ব্যবহারকারী রিপোর্ট অ্যাকশন তৈরি করে।
  7. মেনু XML আগে তৈরি উইন্ডো অ্যাকশনকে মেনুর সঙ্গে যুক্ত করে।
- `"application": True` অ্যাড-অনকে একটি অ্যাপ হিসেবে চিহ্নিত করে। `"installable": True` সেটি ইনস্টল করার অনুমতি দেয়।

সিনট্যাক্স Python-এর হলেও কী-গুলোর অর্থ Odoo নির্ধারণ করে। এটি মডিউলের নিজের কোড থেকে পড়া সাধারণ সেটিংস ডিকশনারি নয়।

## ৬. `models/__init__.py` — মডেল ফাইল ইমপোর্ট

```python
from . import equipment_rental
from . import sale_order
```

দুটিই বর্তমান `models` প্যাকেজ থেকে সাধারণ Python ইমপোর্ট। প্রথমটি নতুন `equipment.rental` মডেল লোড করে। দ্বিতীয়টি বিদ্যমান `sale.order` মডেলের সম্প্রসারণ লোড করে। এই ফাইল নিজে কোনো ফিল্ড সংজ্ঞায়িত করে না।

## ৭. Python মডেল পড়ার আগে Odoo-র কয়েকটি ধারণা

| পরিভাষা | অর্থ |
|---|---|
| মডেল (Model) | Odoo-র একটি ব্যবসায়িক অবজেক্ট; সাধারণত ডেটাবেসের একটি টেবিলের সঙ্গে যুক্ত |
| রেকর্ড (Record) | একটি মডেলের একটি ইনস্ট্যান্স বা সারি |
| ফিল্ড (Field) | মডেলের বৈশিষ্ট্য, যার মান Odoo সংরক্ষণ বা হিসাব করে |
| ORM | Object-Relational Mapper; Python দিয়ে ডেটাবেসের রেকর্ড ব্যবহারের স্তর |
| রেকর্ডসেট (Recordset) | শূন্য, একটি বা একাধিক রেকর্ডের Odoo সংগ্রহ |
| `self` | যে রেকর্ডসেটের ওপর মেথডটি কাজ করছে |
| ডেকোরেটর | `@api.depends`-এর মতো Python সিনট্যাক্স, যা মেথডে অতিরিক্ত আচরণ যোগ করে |
| `create()` | রেকর্ড তৈরির ORM মেথড |
| `write()` | রেকর্ড আপডেটের ORM মেথড |
| কনস্ট্রেইন্ট | অবৈধ ডেটা সংরক্ষণ আটকানোর যাচাই মেথড |
| `env` | বর্তমান Odoo এনভায়রনমেন্ট: ব্যবহারকারী, কোম্পানি কনটেক্সট, ডেটাবেস কার্সর ও মডেল ব্যবহারের সুযোগ |

নিচের অধিকাংশ ক্লাস ও ফিল্ড টাইপ Odoo-র। ক্লাস, লুপ, ডিকশনারি, সেট, `super()`, ল্যাম্বডা, ইমপোর্ট ও তারিখের বিয়োগ Python-এর নিজস্ব সুবিধা।

## ৮. `models/equipment_rental.py` — ইমপোর্ট

```python
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
```

- `_()` ব্যবহারকারীর বার্তাকে অনুবাদযোগ্য করে।
- `api` থেকে `@api.depends`, `@api.constrains`, `@api.model` ও `@api.model_create_multi`-এর মতো ডেকোরেটর আসে।
- `fields` থেকে `Char`, `Many2one`, `Date`, `Integer`, `Monetary`, `Selection` ও `Text`-এর মতো ফিল্ড তৈরি হয়।
- `models` থেকে বেস ক্লাস `models.Model` আসে।
- `UserError` ব্যবহারকারীকে ব্যবসায়িক নিয়মের ত্রুটি জানাতে ব্যবহৃত হয়। `ValidationError` জানায় যে ডেটা যাচাইয়ে ব্যর্থ হয়েছে।

এই ইমপোর্টগুলো Odoo ফ্রেমওয়ার্কের, Python স্ট্যান্ডার্ড লাইব্রেরির নয়।

## ৯. `EquipmentRental` মডেল ক্লাস

```python
class EquipmentRental(models.Model):
```

`class` Python-এ ক্লাস ঘোষণার সিনট্যাক্স; `EquipmentRental` হলো ডেভেলপারের ব্যবহৃত ক্লাসের নাম। `models.Model` থেকে ইনহেরিট করায় মডেলটি ফিল্ড, রেকর্ডসেট, তৈরি/আপডেট/সার্চ, অ্যাক্সেস যাচাই ও ডেটাবেস সংযোগের মতো ORM সুবিধা পায়।

### ৯.১ মডেলের পরিচয় ও সাজানোর ক্রম

```python
_name = "equipment.rental"
_description = "Equipment Rental"
_order = "start_date desc, id desc"
_check_company_auto = True
```

- `_name` মডেলের টেকনিক্যাল নাম। Odoo সাধারণত ডট বদলে আন্ডারস্কোর বসিয়ে `equipment.rental` থেকে টেবিলের নাম `equipment_rental` করে।
- `_description` ইন্টারফেস ও টেকনিক্যাল তথ্যে দেখানোর মতো পাঠযোগ্য বিবরণ।
- `_order` অন্য কোনো ক্রম দেওয়া না হলে কীভাবে রেকর্ড সাজানো হবে তা বলে। `start_date desc` পরের তারিখ আগে আনে; তারিখ সমান হলে `id desc` বড় ID আগে আনে।
- `_check_company_auto = True` থাকলে `check_company=True` দেওয়া রিলেশনাল ফিল্ডগুলোর কোম্পানি সামঞ্জস্য Odoo নিজে যাচাই করে।

অ্যাসাইনমেন্টের সিনট্যাক্স Python-এর; কনফিগারেশনের মানগুলো Odoo ব্যাখ্যা করে।

### ৯.২ অনুমোদিত স্ট্যাটাস পরিবর্তন

```python
_ALLOWED_STATE_TRANSITIONS = {
    "draft": {"confirmed", "cancelled"},
    "confirmed": {"returned", "cancelled"},
    "returned": {"draft"},
    "cancelled": {"draft"},
}
```

ডিকশনারির প্রতিটি কী বর্তমান স্ট্যাটাস, আর তার মান হলো পরবর্তী অনুমোদিত স্ট্যাটাসের Python সেট। `draft` থেকে `confirmed` বা `cancelled`; `confirmed` থেকে `returned` বা `cancelled`; `returned` বা `cancelled` থেকে আবার `draft`।

নামের প্রথম আন্ডারস্কোরটি Python-এ অভ্যন্তরীণ ব্যবহারের রীতি; এটি ডেটাবেস ফিল্ড নয়। সেটে অনন্য মান থাকে এবং `in` দিয়ে কোনো মান আছে কি না দেখা যায়। `write()` এই ম্যাপ ব্যবহার করে।

## ১০. ফিল্ডের সংজ্ঞা

মডেল ক্লাসে ফিল্ড ঘোষণা করা হয়। মডেল রেজিস্ট্রি ও ডেটাবেস স্কিমা তৈরি করার সময় Odoo সেগুলো পড়ে।

### আলাদা টেক্সট না রেখে বিদ্যমান রেকর্ডের সঙ্গে সম্পর্ক কেন?

গ্রাহক বা সরঞ্জামের নাম কপি করে রাখলে একই গ্রাহক বা পণ্যকে একাধিক ভাড়ায় খোঁজা ও মিলিয়ে দেখা কঠিন হতো। এখানে Contacts ও Products-এর রেকর্ডের সঙ্গে সম্পর্ক রাখা হয়। তাই গ্রাহকের ঠিকানার মতো তথ্য PDF তৈরির সময় মূল Contact থেকেই পড়া যায়। `ondelete="restrict"` ভাড়ায় ব্যবহৃত গ্রাহক বা পণ্য মুছতে বাধা দিয়ে সেই সম্পর্কটি ধরে রাখে। কোটেশন ঐচ্ছিক বলে সেখানে আলাদা সিদ্ধান্ত নেওয়া হয়েছে: কোটেশন মুছে গেলেও ভাড়ার রেকর্ড রাখা হয়।

ভাড়ার রেকর্ডে কোম্পানি রাখারও দুটি ব্যবহার আছে। প্রথমত, এটি বলে রেকর্ডটি কোন প্রতিষ্ঠানের এবং কোন মুদ্রায় মূল্য দেখানো হবে। দ্বিতীয়ত, অ্যাক্সেসের রুল ও রিলেশনের সামঞ্জস্য যাচাইয়ের ভিত্তি দেয়। এ দুটো পরীক্ষা এক নয়: একটি ঠিক করে কে রেকর্ডটি ব্যবহার করতে পারবেন, অন্যটি ঠিক করে কোন গ্রাহক, পণ্য বা Sales রেকর্ডের সঙ্গে সম্পর্কটি সামঞ্জস্যপূর্ণ।

### ১০.১ ভাড়ার রেফারেন্স — `name`

```python
name = fields.Char(
    string="Rental Reference",
    required=True,
    copy=False,
    default=lambda self: _("New"),
)
```

`name` একই সঙ্গে Python অ্যাট্রিবিউট ও Odoo ফিল্ডের নাম। `fields.Char` ছোট টেক্সট রাখে। `string` ইন্টারফেসে দেখানো লেবেল, `required=True` মানটিকে বাধ্যতামূলক করে এবং `copy=False` ডুপ্লিকেট করার সময় পুরোনো রেফারেন্স কপি হতে দেয় না। এটি নিজে রেফারেন্সের অনন্যতা নিশ্চিত করে না। `default` প্রাথমিক মান দেয়; মান দরকার হলে Odoo `lambda self: ...` নামহীন Python ফাংশনটি চালায়। `_()`-এর জন্য `New` অনুবাদযোগ্য।

কোডে কোনো সিকোয়েন্স নেই, তাই `New` নিজে থেকে `RENT/2026/001` হবে না। ফর্মের প্লেসহোল্ডার শুধু উদাহরণ।

### ১০.২ গ্রাহক — `customer_id`

```python
customer_id = fields.Many2one(
    comodel_name="res.partner",
    string="Customer",
    required=True,
    ondelete="restrict",
    check_company=True,
)
```

`Many2one` মানে প্রতিটি ভাড়া একজন গ্রাহককে নির্দেশ করে; একই গ্রাহকের একাধিক ভাড়া থাকতে পারে। `comodel_name` Odoo-র `base` মডিউলের Contacts/Partners মডেল `res.partner` নির্দেশ করে। গ্রাহক বাধ্যতামূলক। `ondelete="restrict"` থাকায় কোনো ভাড়ায় ব্যবহৃত গ্রাহককে মুছে ফেলা যায় না; `check_company=True` রিলেশনটির কোম্পানি সামঞ্জস্য যাচাই করায়।

### ১০.৩ সরঞ্জাম — `equipment_id`

```python
equipment_id = fields.Many2one(
    comodel_name="product.product",
    string="Equipment",
    required=True,
    ondelete="restrict",
    check_company=True,
)
```

এই `Many2one`-এর লক্ষ্য `product.product`, Odoo-র পণ্যের ভ্যারিয়েন্ট মডেল। ম্যানিফেস্টের `product` নির্ভরতা সেটি এনে দেয়। সরঞ্জাম নির্বাচন বাধ্যতামূলক। ব্যবহৃত পণ্য মুছতে `ondelete="restrict"` বাধা দেয়; কোম্পানি সামঞ্জস্যও যাচাই হয়। আলাদা সরঞ্জাম মাস্টার মডেল নেই; Odoo-র পণ্যই সরঞ্জাম হিসেবে ব্যবহৃত হয়।

### ১০.৪ সংশ্লিষ্ট Sales কোটেশন — `sale_order_id`

```python
sale_order_id = fields.Many2one(
    comodel_name="sale.order",
    string="Sales Quotation",
    ondelete="set null",
    copy=False,
    check_company=True,
)
```

`sale` মডিউলের `sale.order` কোটেশন ও অর্ডার উভয়ের মডেল। `required=True` নেই বলে সম্পর্কটি ঐচ্ছিক। `ondelete="set null"`-এর কারণে Sales রেকর্ড মুছলে ভাড়া মুছে যায় না; শুধু সংযোগ খালি হয়। ডুপ্লিকেট ভাড়ায় সম্পর্কটি কপি হয় না। রিলেশনের কোম্পানি সামঞ্জস্যও যাচাই হয়।

### ১০.৫ শুরুর তারিখ — `start_date`

```python
start_date = fields.Date(
    string="Start Date",
    required=True,
    default=fields.Date.context_today,
)
```

`fields.Date` সময় ছাড়া শুধু তারিখ রাখে, আর ফিল্ডটি বাধ্যতামূলক। `fields.Date.context_today` বর্তমান কনটেক্সট বা ব্যবহারকারীর টাইমজোন অনুযায়ী আজকের তারিখ নির্ধারণ করে। এখানে ফাংশনটি কল না করে ডিফল্ট দেওয়ার জন্য পাঠানো হয়েছে; দরকার হলে Odoo সেটি কল করে।

### ১০.৬ শেষের তারিখ — `end_date`

```python
end_date = fields.Date(
    string="End Date",
    required=True,
    default=fields.Date.context_today,
)
```

এটিও বাধ্যতামূলক Date ফিল্ড, একই কনটেক্সটভিত্তিক ডিফল্টসহ। তাই তারিখ দুটি না বদলালে ভাড়ার মেয়াদ এক দিন হয়।

### ১০.৭ পরিমাণ — `quantity`

```python
quantity = fields.Integer(
    string="Quantity",
    required=True,
    default=1,
)
```

`fields.Integer` পূর্ণসংখ্যা রাখে। ডিফল্ট পরিমাণ এক। একটি আলাদা কনস্ট্রেইন্ট শূন্য ও ঋণাত্মক পরিমাণ প্রত্যাখ্যান করে।

### ১০.৮ দৈনিক ভাড়া — `rental_price`

```python
rental_price = fields.Monetary(
    string="Daily Rental Price",
    required=True,
    default=0.0,
    currency_field="currency_id",
)
```

এটি প্রতি ইউনিটের দৈনিক ভাড়ার `Monetary` ফিল্ড। এর ডিফল্ট শূন্য। `currency_field="currency_id"` যে মুদ্রার প্রতীক ও ফরম্যাট ব্যবহার করতে হবে তা জানায়। `currency_id` একই মডেলে আছে। তাই UI-তে এটি শুধু দশমিক সংখ্যা নয়; Odoo সংশ্লিষ্ট মুদ্রা অনুযায়ী মানটি দেখায়।

### ১০.৯ মেয়াদ — `duration_days`

```python
duration_days = fields.Integer(
    string="Duration (Days)",
    compute="_compute_duration_days",
    store=True,
)
```

এটি একটি হিসাব করা Integer ফিল্ড। `compute` কোন মেথডটি মান হিসাব করবে তা জানায়। `store=True` ফল ডেটাবেসে রাখে, যা সার্চ, গ্রুপিং, সাজানো ও রিপোর্টে কাজে লাগে। হিসাব শুরুর ও শেষের দিন দুটিই ধরে।

### ১০.১০ মোট খরচ — `total_cost`

```python
total_cost = fields.Monetary(
    string="Total Rental Cost",
    compute="_compute_total_cost",
    store=True,
    currency_field="currency_id",
)
```

Odoo `_compute_total_cost` দিয়ে মান হিসাব করে ডেটাবেসে রাখে এবং `currency_id` অনুযায়ী মুদ্রা দেখায়। সূত্র: `duration_days × quantity × rental_price`।

### ১০.১১ স্ট্যাটাস — `state`

```python
state = fields.Selection(
    selection=[
        ("draft", "Draft"),
        ("confirmed", "Confirmed"),
        ("returned", "Returned"),
        ("cancelled", "Cancelled"),
    ],
    string="Status",
    required=True,
    default="draft",
    copy=False,
)
```

`Selection` ফিল্ডকে নির্দিষ্ট কয়েকটি মানের মধ্যে সীমাবদ্ধ রাখে। প্রতিটি জোড়ায় প্রথমটি সংরক্ষিত মান (যেমন `draft`), দ্বিতীয়টি পর্দায় দেখানো লেবেল (`Draft`)। ফিল্ডটি খালি রাখা যায় না। ডিফল্ট `draft`; ডুপ্লিকেট পুরোনো স্ট্যাটাস কপি করে না। কোন স্ট্যাটাস থেকে কোনটিতে যাওয়া যাবে তা Selection নয়, কাস্টম `write()` নির্ধারণ করে।

### ১০.১২ কোম্পানি — `company_id`

```python
company_id = fields.Many2one(
    comodel_name="res.company",
    string="Company",
    required=True,
    default=lambda self: self.env.company,
)
```

বাধ্যতামূলক `Many2one`-টি `res.company` নির্দেশ করে। `self.env` বর্তমান Odoo এনভায়রনমেন্ট, আর `self.env.company` বর্তমান সক্রিয় কোম্পানি। ল্যাম্বডার কারণে ডিফল্ট প্রয়োজনের সময় সক্রিয় কোম্পানি পড়া হয়।

### ১০.১৩ মুদ্রা — `currency_id`

```python
currency_id = fields.Many2one(
    comodel_name="res.currency",
    string="Currency",
    related="company_id.currency_id",
    store=True,
    readonly=True,
)
```

মুদ্রার মডেল `res.currency`। `related="company_id.currency_id"`-এর কারণে মানটি নির্বাচিত কোম্পানির মুদ্রা অনুসরণ করে। `store=True` ডেটাবেসে রাখে এবং `readonly=True` ব্যবহারকারীকে ভাড়ার ফর্মে আলাদা মুদ্রা বাছতে দেয় না। ভাড়া ও মোট খরচের মুদ্রা তাই কোম্পানি থেকেই নির্ধারিত হয়।

### ১০.১৪ নোট — `notes`

```python
notes = fields.Text(string="Notes")
```

`fields.Text` বড় লেখা রাখার ফিল্ড। এখানে `required=True` নেই, তাই ভাড়ার অতিরিক্ত শর্ত বা অভ্যন্তরীণ নোট দেওয়া ঐচ্ছিক।

## ১১. `create()` ওভাররাইড — নতুন রেকর্ড যাচাই

```python
@api.model_create_multi
def create(self, vals_list):
    for vals in vals_list:
        if vals.get("state", "draft") != "draft":
            raise UserError(_("A new rental must start in the draft state."))
    return super().create(vals_list)
```

1. `@api.model_create_multi` জানায়, একটি কলেই একাধিক রেকর্ড তৈরি করা যায়।
2. `vals_list` ডিকশনারির তালিকা; প্রতিটিতে একটি নতুন রেকর্ডের মান থাকে। `for vals in vals_list` প্রতিটি ডিকশনারি পরীক্ষা করে।
3. `vals.get("state", "draft")` দেওয়া স্ট্যাটাস পড়ে; কী না থাকলে এই যাচাইয়ের জন্য `draft` ধরে। সরাসরি অন্য স্ট্যাটাস দিলে `UserError` তৈরি বন্ধ করে।
4. `super().create(vals_list)` মূল ORM মেথডকে ডিফল্ট প্রয়োগ, ফিল্ডের মান রূপান্তর ও রেকর্ড তৈরি করতে দেয়। `return` নতুন রেকর্ডসেট ফেরত দেয়।

এখানে কাস্টম পদ্ধতি Odoo-র পুরো তৈরির প্রক্রিয়া বদলায় না; শুধু একটি নিয়ম যোগ করে। খেয়াল করুন, চেকটি কেবল ইনপুট ডিকশনারি দেখে; ORM পরে যে ডিফল্ট বসায়, সেটি এই চেকে আবার যাচাই হয় না।

## ১২. `write()` ওভাররাইড — কার্যপ্রবাহ বলবৎ করা

```python
def write(self, vals):
    if "state" in vals:
        new_state = vals["state"]
        for rental in self:
            allowed_states = self._ALLOWED_STATE_TRANSITIONS.get(
                rental.state, set()
            )
            if new_state != rental.state and new_state not in allowed_states:
                raise UserError(
                    _(
                        "Rental status cannot change from %(current)s "
                        "to %(new)s.",
                        current=rental.state,
                        new=new_state,
                    )
                )
    return super().write(vals)
```

- `vals`-এ যেসব ফিল্ড আপডেট হবে সেগুলো থাকে। `"state" in vals` দিয়ে মেথডটি দেখে স্ট্যাটাস আপডেট হচ্ছে কি না।
- `vals["state"]` থেকে চাওয়া নতুন স্ট্যাটাস পড়ে এবং `for rental in self` দিয়ে প্রতিটি প্রভাবিত রেকর্ড যাচাই করে।
- `.get(rental.state, set())` ম্যাপ থেকে অনুমোদিত পরের স্ট্যাটাস আনে; অপ্রত্যাশিত বর্তমান স্ট্যাটাস হলে খালি সেট ব্যবহার করে।
- একই স্ট্যাটাস আবার লেখা যায়। অন্য কোনো মান ম্যাপে অনুমোদিত না হলে `UserError` পুরো আপডেট থামায়। `%(current)s` ও `%(new)s` অনুবাদযোগ্য বার্তার নামযুক্ত প্লেসহোল্ডার।
- যাচাই পাস করলে `super().write(vals)` Odoo-র স্বাভাবিক আপডেট চালায়।

বাটন ছাড়াও Python মেথড, ইমপোর্ট, অটোমেশন বা RPC থেকে `write()` ডাকা যেতে পারে। তাই নিয়মটি শুধু ফর্মে না রেখে ORM স্তরে রাখা হয়েছে।

**কেন তৈরির নিয়ম আর পরিবর্তনের নিয়ম আলাদা?** নতুন ভাড়ার কোনো আগের স্ট্যাটাস নেই, তাই `create()`-এর কাজ শুরুর মান যাচাই করা। বিদ্যমান ভাড়ায় নতুন মান ঠিক কি না বুঝতে বর্তমান স্ট্যাটাসও জানতে হয়; তাই `write()`-এ দুটো মান তুলনা করা হয়। যেমন, `Returned` একটি বৈধ স্ট্যাটাস, কিন্তু `Draft` থেকে সরাসরি `Returned` করা বৈধ নয়। এই যাচাই শুধু স্ট্যাটাসের ক্রম রক্ষা করে; `Confirm` স্টক রিজার্ভ করে না এবং নিশ্চিত ভাড়ার তারিখ বা মূল্যও লক করে না।

## ১৩. মেয়াদ হিসাবের মেথড

```python
@api.depends("start_date", "end_date")
def _compute_duration_days(self):
    for rental in self:
        if rental.start_date and rental.end_date:
            rental.duration_days = max(
                (rental.end_date - rental.start_date).days + 1,
                0,
            )
        else:
            rental.duration_days = 0
```

`@api.depends("start_date", "end_date")` বলে কোন ফিল্ড বদলালে ORM হিসাবটি আবার চালাবে। মেথডটি প্রতিটি রেকর্ডে দুই তারিখই আছে কি না দেখে। Python-এ দুটি তারিখ বিয়োগ করলে `datetime.timedelta` পাওয়া যায়; `.days` থেকে দিনের ব্যবধান আসে। `+ 1` দিয়ে দুই প্রান্তের দিনই গণনা করা হয়: ২ থেকে ২ ডিসেম্বর এক দিন, ২ থেকে ৪ ডিসেম্বর তিন দিন। `max(value, 0)` সাময়িক ভুল তারিখে ঋণাত্মক মান এড়ায়। কোনো তারিখ অনুপস্থিত হলে মেয়াদ শূন্য।

ভুল তারিখ সংরক্ষণ আটকায় নিচের আলাদা কনস্ট্রেইন্ট; `max()` সম্পাদনার সময় হিসাবের সীমা ঠিক রাখে।

## ১৪. মোট খরচ হিসাবের মেথড

```python
@api.depends("duration_days", "quantity", "rental_price")
def _compute_total_cost(self):
    for rental in self:
        rental.total_cost = (
            rental.duration_days * rental.quantity * rental.rental_price
        )
```

`@api.depends(...)` অনুযায়ী মেয়াদ, পরিমাণ বা দৈনিক ভাড়া বদলালে হিসাব আবার চলে। প্রতিটি ভাড়ায় মেথডটি তিনটি মান গুণ করে `total_cost`-এ রাখে। `compute` ও `store=True` দেওয়া থাকায় Odoo পুনর্গণনা ও সংরক্ষণ সামলায়। উদাহরণ: ৩ দিন × ২ ইউনিট × ৫০.০০ = ৩০০.০০।

**কেন হিসাবটি মডেলে, ফর্ম বা PDF-এ নয়?** ২–৪ ডিসেম্বর ভাড়ার শেষ তারিখ ৫ ডিসেম্বর করলে মেয়াদ ৩ থেকে ৪ দিন হয়। দুইটি জেনারেটরের দৈনিক দর ৫০.০০ থাকলে মোট ৩০০.০০ থেকে ৪০০.০০ হয়। মডেলে একবার হিসাব করায় তালিকা, ফর্ম ও চুক্তি একই ফল ব্যবহার করে; কোনো পর্দার জন্য আলাদা সূত্র রাখতে হয় না। ফল ডেটাবেসে রাখায় ভাড়াগুলোকে মেয়াদ বা খরচ অনুযায়ী সার্চ ও সাজানোও যায়। অন্যদিকে শেষ তারিখ শুরুর আগের দিন দিলে কেবল মেয়াদ শূন্য দেখানো যথেষ্ট নয়: সেটি ভুল বুকিং, তাই তারিখের কনস্ট্রেইন্ট সংরক্ষণ আটকায়।

## ১৫. কনস্ট্রেইন্ট — অবৈধ মান প্রত্যাখ্যান

### ১৫.১ তারিখ যাচাই

```python
@api.constrains("start_date", "end_date")
def _check_rental_dates(self):
    for rental in self:
        if (
            rental.start_date
            and rental.end_date
            and rental.end_date < rental.start_date
        ):
            raise ValidationError(
                _("The rental end date cannot be earlier than the start date.")
            )
```

`@api.constrains(...)` দেওয়া থাকলে create/write-এ তালিকাভুক্ত ফিল্ড পরিবর্তনের সময় যাচাই চালায়। লুপটি প্রতিটি ভাড়ায় আগে দুই তারিখের উপস্থিতি দেখে। তারপর `<` দিয়ে তুলনা করে। শেষের তারিখ আগে হলে `ValidationError` ডেটা সংরক্ষণ আটকায়।

### ১৫.২ পরিমাণ যাচাই

```python
@api.constrains("quantity")
def _check_quantity(self):
    for rental in self:
        if rental.quantity <= 0:
            raise ValidationError(_("Rental quantity must be greater than zero."))
```

`quantity` বদলালে এই যাচাই চলে। Python-এর `<=` মানে ছোট অথবা সমান, তাই শূন্য ও ঋণাত্মক মান গ্রহণ করা হয় না।

### ১৫.৩ দৈনিক মূল্য যাচাই

```python
@api.constrains("rental_price")
def _check_rental_price(self):
    for rental in self:
        if rental.rental_price < 0:
            raise ValidationError(_("Rental price cannot be negative."))
```

ঋণাত্মক দৈনিক ভাড়া নেওয়া যায় না। শূন্য গ্রহণযোগ্য, কারণ শর্তটি `< 0`, `<= 0` নয়।

### ১৫.৪ কোটেশন ও গ্রাহকের সামঞ্জস্য

```python
@api.constrains("customer_id", "sale_order_id")
def _check_quotation_customer(self):
    for rental in self:
        if (
            rental.sale_order_id
            and rental.sale_order_id.partner_id != rental.customer_id
        ):
            raise ValidationError(
                _("The rental customer must match the quotation customer.")
            )
```

ভাড়ার গ্রাহক বা কোটেশন বদলালে এটি চলে। কোনো কোটেশন যুক্ত থাকলে তার `partner_id` (Sales গ্রাহক) এবং ভাড়ার `customer_id` তুলনা করা হয়। `!=` দিয়ে অমিল ধরা পড়লে `ValidationError` হয়। তাই গ্রাহক A-এর ভাড়ায় গ্রাহক B-এর কোটেশন যুক্ত হয় না।

## ১৬. বাটনের মেথড ও কার্যপ্রবাহ

এগুলো মডেলের Python মেথড। XML ফর্মের `type="object"` বাটন এগুলোকে ডাকে। মেথডগুলো ORM-এর `write()`-এ ডিকশনারি পাঠায়; সেখানেই স্ট্যাটাস পরিবর্তনের নিয়ম যাচাই ও ডেটাবেস আপডেট হয়।

```python
def action_confirm(self):
    self.write({"state": "confirmed"})
```

খসড়া ভাড়াকে নিশ্চিত করে; ফেরত বা বাতিল ভাড়া থেকে সরাসরি নিশ্চিত করে না।

```python
def action_return(self):
    self.write({"state": "returned"})
```

নিশ্চিত ভাড়ায় সরঞ্জাম ফেরত দেওয়া হয়েছে বলে চিহ্নিত করে।

```python
def action_cancel(self):
    self.write({"state": "cancelled"})
```

খসড়া বা নিশ্চিত ভাড়া বাতিল করে।

```python
def action_reset_to_draft(self):
    self.write({"state": "draft"})
```

ফেরত বা বাতিল ভাড়াকে আবার খসড়ায় নেয়।

## ১৭. `models/sale_order.py` — Sales মডেলের সম্প্রসারণ

এই ফাইল নতুন Sales মডেল তৈরি করে না। এটি বিদ্যমান `sale.order`-এ ভাড়ার ফিল্ড ও মেথড যোগ করে।

**কেন একটি সংযোগ দুই দিক থেকে দেখা হয়?** ভাড়ার `sale_order_id` বলে সেটি কোন কোটেশনের, আর কোটেশনের `rental_ids` একই সম্পর্ক উল্টো দিক থেকে দেখায়। আলাদা তালিকা হাতে আপডেট করতে হয় না। সামঞ্জস্যও দুই দিকে রক্ষা করতে হয়: ভাড়ায় ভুল গ্রাহকের কোটেশন বাছা যেমন সমস্যা, তেমনি আগে থেকে ভাড়া যুক্ত থাকা কোটেশনের গ্রাহক বা কোম্পানি পরে বদলে ফেলাও সমস্যা। তাই ভাড়া ও Sales—দুই মডেলেই নিজ নিজ পরিবর্তনের জন্য যাচাই আছে। এই সম্পর্ক কোটেশনের লাইন বা মূল্য বদলায় না।

### ১৭.১ ইমপোর্ট

```python
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
```

`_` অনুবাদযোগ্য ত্রুটির জন্য, `api` ডেকোরেটরের জন্য, `fields` ফিল্ড ঘোষণার জন্য, `models` ইনহেরিট্যান্সের জন্য এবং `ValidationError` অসামঞ্জস্যপূর্ণ Sales রেকর্ড প্রত্যাখ্যানের জন্য।

### ১৭.২ বিদ্যমান মডেলে যোগ করা

```python
class SaleOrder(models.Model):
    _inherit = "sale.order"
```

`SaleOrder` Python ক্লাসটি `models.Model`-এর ওপর ভিত্তি করে। এখানে `_name` নেই; `_inherit = "sale.order"` দিয়ে `sale` অ্যাড-অনের বিদ্যমান মডেলে যোগ করা হয়েছে। এই ক্লাসের নামে নতুন মডেল বা টেবিল তৈরি হয় না।

### ১৭.৩ কোটেশনের সব ভাড়া — `One2many`

```python
rental_ids = fields.One2many(
    comodel_name="equipment.rental",
    inverse_name="sale_order_id",
    string="Equipment Rentals",
)
```

`comodel_name` হলো সংশ্লিষ্ট রেকর্ডের মডেল `equipment.rental`। `inverse_name="sale_order_id"` ভাড়ার বিপরীত `Many2one` ফিল্ডটি নির্দেশ করে। একটি কোটেশনের একাধিক ভাড়া থাকতে পারে। `One2many`-এর জন্য আলাদা foreign-key কলাম লাগে না; Odoo বিপরীত ফিল্ডটি অনুসরণ করে। `string` হলো লেবেল।

### ১৭.৪ ভাড়ার সংখ্যা হিসাব

```python
rental_count = fields.Integer(
    string="Rental Count",
    compute="_compute_rental_count",
)
```

Integer ফিল্ডটির মান `_compute_rental_count` থেকে আসে। `store=True` নেই, তাই ফল ডেটাবেসে আলাদা করে সংরক্ষিত হয় না।

```python
@api.depends("rental_ids")
def _compute_rental_count(self):
    for order in self:
        order.rental_count = len(order.rental_ids)
```

`@api.depends("rental_ids")` ভাড়ার সংযোগ বদলালে পুনর্গণনার কথা জানায়। মেথডটি প্রতিটি অর্ডারের `rental_ids` থেকে Python-এর `len()` দিয়ে ভাড়ার সংখ্যা গোনে। ফল Sales ফর্মের স্মার্ট বাটনে দেখা যায়।

### ১৭.৫ সংযুক্ত ভাড়ার সঙ্গে গ্রাহক ও কোম্পানির সামঞ্জস্য

```python
@api.constrains("partner_id", "company_id")
def _check_linked_rental_consistency(self):
    for order in self:
        inconsistent_rentals = order.sudo().rental_ids.filtered(
            lambda rental: (
                rental.customer_id != order.partner_id
                or rental.company_id != order.company_id
            )
        )
        if inconsistent_rentals:
            raise ValidationError(
                _(
                    "You cannot change the quotation customer or company "
                    "while it has rentals linked to the previous values."
                )
            )
```

কোটেশনের `partner_id` বা `company_id` বদলালে চেকটি চালানো হয়। `sudo()` দিয়ে সংযুক্ত ভাড়া পড়ায় বর্তমান ব্যবহারকারীর রেকর্ড অ্যাক্সেসের সীমার কারণে কোনো সংযুক্ত ভাড়া যাচাইয়ের বাইরে থাকে না। `.filtered()` প্রতিটি ভাড়ায় ল্যাম্বডা চালিয়ে গ্রাহক **বা** কোম্পানি না-মেলা রেকর্ডগুলো বেছে নেয়। এমন কোনো রেকর্ড থাকলেই `ValidationError` ওঠে। ফলে কোটেশনের গ্রাহক বা কোম্পানি বদলে ভাড়াগুলোকে পুরোনো মানে ফেলে রাখা যায় না।

### ১৭.৬ কোটেশন থেকে ভাড়া খোলা

```python
def action_view_rentals(self):
    self.ensure_one()
    action = self.env.ref(
        "equipment_rental.action_equipment_rental"
    ).read()[0]
    action["domain"] = [("sale_order_id", "=", self.id)]
    action["context"] = {
        "default_sale_order_id": self.id,
        "default_customer_id": self.partner_id.id,
        "default_company_id": self.company_id.id,
    }
    return action
```

- স্মার্ট বাটন `action_view_rentals()` ডাকে। `ensure_one()` নিশ্চিত করে ঠিক একটি Sales রেকর্ড আছে।
- `env.ref()` দিয়ে `equipment_rental_views.xml`-এ সংজ্ঞায়িত উইন্ডো অ্যাকশনের এক্সটার্নাল ID খোঁজা হয়। `.read()[0]` ফলের প্রথম ডিকশনারি নেয়।
- তিন অংশের ডোমেইন (ফিল্ড, অপারেটর, মান) `sale_order_id`-কে বর্তমান অর্ডারের `id`-এর সঙ্গে মিলিয়ে তালিকা সীমিত করে।
- `default_sale_order_id`, `default_customer_id` ও `default_company_id` হলো Odoo কনটেক্সট কী। এই অ্যাকশন থেকে নতুন ভাড়া তৈরি করলে সেগুলো সংশ্লিষ্ট ফিল্ডের ডিফল্ট দেয়। `.id` রেকর্ডের ডেটাবেস ID দেয়।
- `return action` ডিকশনারিটি ওয়েব ক্লায়েন্টে পাঠায়; ক্লায়েন্ট সেটি দিয়ে তালিকা বা ফর্ম খোলে।

## ১৮. ব্রাউজার থেকে ডেটাবেস পর্যন্ত

1. ব্যবহারকারী ব্রাউজারে Equipment Rental মেনু খোলেন।
2. ওয়েব ক্লায়েন্ট XML-এ নির্ধারিত উইন্ডো অ্যাকশন ও ভিউয়ের তথ্য চায়। সার্ভারের উত্তর থেকে তালিকা ও ফর্ম দেখায়।
3. ব্যবহারকারী ফর্ম পূরণ করে **Save** চাপেন। Odoo-র নিজস্ব RPC ব্যবস্থায় ফিল্ডের মান সার্ভারে যায়।
4. মডেলের কাস্টম `create()` ইনপুটে সরাসরি দেওয়া স্ট্যাটাস যাচাই করে মূল ORM মেথড ডাকে। ORM ডিফল্ট প্রয়োগ, অ্যাক্সেস যাচাই, ডেটা যাচাই ও হিসাব করা ফিল্ড সংরক্ষণ পরিচালনা করে।
5. সার্ভার ফল দেয় এবং ব্রাউজার পর্দা আপডেট করে।

**Confirm** চাপলে XML বাটনে নির্দিষ্ট Python মেথড সার্ভারে চলে। সে `write()` ডাকে; স্ট্যাটাস পরিবর্তন বৈধ হলে রেকর্ড আপডেট হয়। ব্রাউজার Python চালায় না। XML শুধু পর্দায় কী দেখাতে হবে ও কোন মেথড ডাকতে হবে বলে দেয়।

## ১৯. একটি পূর্ণ উদাহরণ

| ফিল্ড | মান |
|---|---:|
| গ্রাহক | উদাহরণ গ্রাহক |
| সরঞ্জাম | জেনারেটর |
| শুরুর তারিখ | ২ ডিসেম্বর |
| শেষের তারিখ | ৪ ডিসেম্বর |
| পরিমাণ | ২ |
| দৈনিক ভাড়া | ৫০.০০ |

শুরু ও শেষ ধরে মেয়াদ: (৪ ডিসেম্বর − ২ ডিসেম্বর) + ১ = ৩ দিন। মোট খরচ: ৩ দিন × ২ জেনারেটর × ৫০.০০ = ৩০০.০০।

রেকর্ড `Draft` থেকে শুরু হয়। ব্যবহারকারী নিশ্চিত করতে পারেন এবং সরঞ্জাম ফেরত এলে `Returned` করতে পারেন। ফেরতের পরে সংশোধন দরকার হলে আবার `Draft`-এ নিতে পারেন।

## ২০. মূল বিষয়

- ব্যবসায়িক নিয়ম চলে সার্ভারে Python ক্লাস ও মেথডে। `models.Model`, ORM ফিল্ড, ডেকোরেটর, এনভায়রনমেন্ট ও এক্সেপশন Odoo-র সুবিধা।
- `sale.order` সম্প্রসারণে বিপরীত সম্পর্ক ও স্মার্ট বাটনের অ্যাকশন যোগ হয়েছে।
- `create()` ও `write()` রেকর্ডের জীবনচক্রের প্রধান ORM মেথড। হিসাব করা ফিল্ড ইনপুটের সঙ্গে মেয়াদ ও মোট খরচ মিলিয়ে রাখে।
- কনস্ট্রেইন্ট ফর্মের বাইরের আপডেটেও ডেটা যাচাই করে। এই মডিউল আলাদা ফ্রন্টএন্ড না বানিয়ে Odoo-র ওয়েব ক্লায়েন্ট ব্যবহার করে।
