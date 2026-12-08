# Equipment Rental — পর্ব ৩: অ্যাক্সেসের নিয়ম, PDF রিপোর্ট, ইনস্টলেশন ও ব্যবহারিক অনুশীলন

**প্রযোজ্য সংস্করণ:** Odoo 18.0  
**পাঠক:** Odoo-তে নতুন ডেভেলপার  
**পর্যালোচিত সোর্স:** `custom_addons/equipment_rental`

এখানে অ্যাক্সেসের নিয়ম ও রিপোর্ট ফাইল, মডিউল ইনস্টল ও চালিয়ে দেখার ধাপ এবং পুরো ফিচারটি কীভাবে একসঙ্গে কাজ করে তা দেখব। মডেল ও ভিউয়ের জন্য দেখুন [পর্ব ১](01_project_structure_and_python_models.bn.md) এবং [পর্ব ২](02_views_menus_and_sales_integration.bn.md)।

## ১. Odoo-তে নিরাপত্তার তিনটি স্তর

1. **গ্রুপ:** ব্যবহারকারী কোন ভূমিকায় আছেন, যেমন Rental User বা Rental Administrator।
2. **Access Control List (ACL):** একটি গ্রুপ কোনো মডেলের রেকর্ড পড়তে, তৈরি করতে, সম্পাদনা করতে বা মুছতে পারে কি না।
3. **রেকর্ড রুল:** মডেলের অনুমতি পাওয়ার পর ব্যবহারকারী কোন নির্দিষ্ট রেকর্ডগুলো ব্যবহার করতে পারেন।

মেনু বা ভিউয়ের ফিল্ডে দেওয়া `groups` শুধু ইন্টারফেসে দৃশ্যমানতা নিয়ন্ত্রণ করে। এটি ACL বা রেকর্ড রুলের বিকল্প নয়। মেনু লুকালেই মডেলের ব্যাকএন্ড অ্যাক্সেস বন্ধ হয় না।

### তিনটি স্তরই কেন লাগে?

ধরুন, ঢাকা ও চট্টগ্রামের দুটি কোম্পানি একই Odoo ডেটাবেস ব্যবহার করে। ঢাকার অপারেটরকে Rental User গ্রুপ দিলে ভাড়ার মেনু দেখা যায় এবং ACL তাঁকে ভাড়া পড়তে, তৈরি করতে ও সম্পাদনা করতে দেয়। কিন্তু তাঁর বর্তমান কোম্পানি কনটেক্সটে শুধু ঢাকা সক্রিয় থাকলে রেকর্ড রুল চট্টগ্রামের ভাড়া দেখাবে না। Rental Administrator-কে মুছে ফেলার অনুমতি দিলেও এই মডিউলের কোম্পানি রুল তাঁর জন্যও প্রযোজ্য। তাই প্রতিদিনের কাজের অনুমতি দিতে গিয়ে অন্য কোম্পানির রেকর্ড বা অপ্রয়োজনীয় মুছে ফেলার অনুমতিও দিতে হয় না।

## ২. `security/equipment_rental_security.xml`

### ২.১ XML-এর মূল কাঠামো ও ডেটা ব্লক

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">
```

প্রথম লাইন XML ঘোষণা; `<odoo>` Odoo ডেটা ফাইলের মূল এলিমেন্ট। `<data>` লোডারের জন্য একাধিক রেকর্ড একত্র করে। `noupdate="1"` মানে রেকর্ডগুলো একবার তৈরি হয়ে গেলে সাধারণ মডিউল আপগ্রেডে Odoo সেগুলো সাধারণত ওভাররাইট করে না। অ্যাডমিন পরিবর্তন করতে পারেন এমন কনফিগারেশনে এটি কাজে লাগে। ফলে পরে XML বদলালেও বিদ্যমান ডেটাবেসে সেই পরিবর্তন প্রয়োগের জন্য আলাদা আপডেট বা মাইগ্রেশন লাগতে পারে।

### ২.২ মডিউলের বিভাগ

```xml
<record id="module_category_equipment_rental" model="ir.module.category">
    <field name="name">Equipment Rental</field>
    <field name="description">Manage equipment rental requests and agreements.</field>
    <field name="sequence">30</field>
</record>
```

Odoo-র বিল্ট-ইন `ir.module.category` মডেলে একটি রেকর্ড তৈরি হয়। `id` এক্সটার্নাল ID, `name` অনুমতির সেটিংসে দেখানো বিভাগের নাম, `description` বিভাগের কাজ বোঝায় এবং `sequence` ইন্টারফেসে ক্রম ঠিক করে। ব্যবহারকারী ও গ্রুপ সেটিংসে সংশ্লিষ্ট অনুমতিগুলো এই বিভাগের অধীনে থাকে।

### ২.৩ Rental User গ্রুপ

```xml
<record id="group_rental_user" model="res.groups">
    <field name="name">User</field>
    <field name="category_id" ref="module_category_equipment_rental"/>
    <field name="implied_ids" eval="[(4, ref('base.group_user'))]"/>
</record>
```

`res.groups` Odoo-র বিল্ট-ইন গ্রুপ মডেল। `name` গ্রুপের লেবেল। `category_id`-এর `ref` উপরের বিভাগের এক্সটার্নাল ID ব্যবহার করে। `implied_ids`-এ অতিরিক্ত গ্রুপের সদস্যপদ নির্ধারিত হয়। ডেটা লোডের সময় `eval` এক্সপ্রেশনটি চালানো হয়। `[(4, ref('base.group_user'))]`-এর `4` হলো Odoo-র রিলেশনাল কমান্ড, যা বিদ্যমান রেকর্ডকে Many2many সম্পর্কে যুক্ত করে। এখানে সেটি বিল্ট-ইন Internal User গ্রুপ। তাই Rental User সাধারণত Odoo-র অভ্যন্তরীণ ব্যবহারকারীও হন।

### ২.৪ Rental Administrator গ্রুপ

```xml
<record id="group_rental_manager" model="res.groups">
    <field name="name">Administrator</field>
    <field name="category_id" ref="module_category_equipment_rental"/>
    <field name="implied_ids" eval="[(4, ref('group_rental_user'))]"/>
    <field name="users"
           eval="[(4, ref('base.user_root')), (4, ref('base.user_admin'))]"/>
</record>
```

আরেকটি `res.groups` রেকর্ড, যার লেবেল `Administrator` এবং বিভাগ Equipment Rental। এটি Rental User গ্রুপ অন্তর্ভুক্ত করে, তাই অ্যাডমিন ওই গ্রুপের অনুমতিও পান। `users`-এ কমান্ড `4` ব্যবহার করে `base.user_root` এবং `base.user_admin`-কে যুক্ত করা হয়েছে। এই দুটি এক্সটার্নাল ID `base` মডিউল থেকে আসে। কোড শুধু ওই দুই বিল্ট-ইন ব্যবহারকারীকে যোগ করে; অন্য কোনো অ্যাডমিন বা মডিউল ইনস্টলকারী স্বয়ংক্রিয়ভাবে এই গ্রুপ পান না।

### ২.৫ মাল্টি-কোম্পানি রেকর্ড রুল

```xml
<record id="rule_equipment_rental_company" model="ir.rule">
    <field name="name">Equipment Rental: allowed companies</field>
    <field name="model_id" ref="model_equipment_rental"/>
    <field name="domain_force">[('company_id', 'in', company_ids)]</field>
    <field name="groups" eval="[(4, ref('group_rental_user'))]"/>
</record>
```

- `ir.rule` Odoo-র বিল্ট-ইন রেকর্ড রুল মডেল। `name` নিয়মের নাম।
- `model_id` নিবন্ধিত `equipment.rental` মডেলের জন্য Odoo-র তৈরি এক্সটার্নাল ID `model_equipment_rental` নির্দেশ করে।
- `domain_force` হলো রেকর্ড ফিল্টার। `[('company_id', 'in', company_ids)]` মানে ভাড়ার কোম্পানি বর্তমান ব্যবহারকারীর কোম্পানি কনটেক্সটে অনুমোদিত কোম্পানিগুলোর একটি হতে হবে।
- `groups` দিয়ে নিয়মটি Rental User গ্রুপে যুক্ত।

এটি রেকর্ড-স্তরের নিয়ম। মডেল পড়ার অনুমতি থাকলেও অনুমোদিত কোম্পানির ভাড়াগুলোতেই অ্যাক্সেস পাওয়া যায়। `</data>` ও `</odoo>` ডেটা ব্লক ও মূল এলিমেন্ট বন্ধ করে।

## ৩. `security/ir.model.access.csv` — মডেলের CRUD অনুমতি

CSV মানে কমা দিয়ে আলাদা করা মান। Odoo এই ফাইল থেকে অ্যাক্সেস নিয়ন্ত্রণের রেকর্ড লোড করে।

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_equipment_rental_user,equipment.rental.user,model_equipment_rental,equipment_rental.group_rental_user,1,1,1,0
access_equipment_rental_manager,equipment.rental.manager,model_equipment_rental,equipment_rental.group_rental_manager,1,1,1,1
```

### ৩.১ হেডার সারি

- `id`: ACL রেকর্ডের এক্সটার্নাল ID।
- `name`: পড়ার মতো নাম।
- `model_id:id`: যে মডেলের জন্য অনুমতি, তার এক্সটার্নাল ID।
- `group_id:id`: যে গ্রুপ অনুমতি পায়, তার এক্সটার্নাল ID।
- `perm_read`: রেকর্ড পড়া।
- `perm_write`: রেকর্ড আপডেট।
- `perm_create`: রেকর্ড তৈরি।
- `perm_unlink`: রেকর্ড মুছে ফেলা।

`:id` প্রত্যয় জানায়, মানটি সাধারণ টেক্সট নয়; অন্য রেকর্ডের এক্সটার্নাল ID।

### ৩.২ Rental User-এর সারি

```csv
access_equipment_rental_user,equipment.rental.user,model_equipment_rental,equipment_rental.group_rental_user,1,1,1,0
```

পড়া, সম্পাদনা ও তৈরির অনুমতিতে `1`, মুছে ফেলার অনুমতিতে `0`। ফলে শুধু এই গ্রুপের অনুমতি থাকলে ব্যবহারকারী ভাড়া দেখতে, তৈরি করতে ও সম্পাদনা করতে পারেন; স্বাভাবিক ORM যাচাইয়ে মুছতে পারেন না।

### ৩.৩ Rental Administrator-এর সারি

```csv
access_equipment_rental_manager,equipment.rental.manager,model_equipment_rental,equipment_rental.group_rental_manager,1,1,1,1
```

মুছে ফেলাসহ চারটি অনুমতিই দেওয়া হয়। এই গ্রুপ Rental User-ও অন্তর্ভুক্ত করে। Odoo সব প্রযোজ্য ACL-এর অনুমতি একত্র করে; একটি গ্রুপ অনুমতি না দিলেও অন্য প্রযোজ্য গ্রুপ সেটি দিতে পারে। ACL মডেল-স্তরে অনুমতি দেয়; কোন কোম্পানির কোন রেকর্ড ব্যবহার করা যাবে তা এখনও রেকর্ড রুলের ওপর নির্ভর করে।

## ৪. `report/equipment_rental_report.xml` — PDF অ্যাকশন ও কাগজের মাপ

এই ফাইল পেপার ফরম্যাট ও রিপোর্ট অ্যাকশন তৈরি করে। পৃষ্ঠার আসল কনটেন্ট `equipment_rental_templates.xml`-এ।

### ৪.১ পেপার ফরম্যাট রেকর্ড

```xml
<record id="paperformat_equipment_rental_agreement" model="report.paperformat">
    <field name="name">Equipment Rental Agreement A4</field>
    <field name="default" eval="False"/>
    <field name="format">A4</field>
    <field name="orientation">Portrait</field>
    <field name="margin_top">40</field>
    <field name="margin_bottom">25</field>
    <field name="margin_left">10</field>
    <field name="margin_right">10</field>
    <field name="header_line" eval="False"/>
    <field name="header_spacing">30</field>
    <field name="dpi">90</field>
</record>
```

- `report.paperformat` PDF পাতার সেটিংসের জন্য Odoo-র বিল্ট-ইন মডেল। `paperformat_equipment_rental_agreement` রেকর্ডের এক্সটার্নাল ID; `name` লেবেল।
- `default` মিথ্যা, তাই এটি সবার জন্য ডিফল্ট পেপার ফরম্যাট নয়। `format` A4 এবং `orientation` খাড়া (Portrait)।
- `margin_top`, `margin_bottom`, `margin_left` ও `margin_right` মিলিমিটারে চারপাশের মার্জিন।
- `header_line` মিথ্যা বলে হেডারের বিভাজক রেখা চাওয়া হয় না। `header_spacing` হেডারের ফাঁক নির্ধারণ করে। `dpi` PDF রেন্ডারিংয়ের রেজোলিউশন।

`eval="False"` হলো Boolean false সংরক্ষণের জন্য Odoo XML ডেটার সিনট্যাক্স; এটি আলাদা `.py` ফাইলের Python স্টেটমেন্ট নয়।

### ৪.২ রিপোর্ট অ্যাকশনের রেকর্ড

```xml
<record id="action_report_equipment_rental" model="ir.actions.report">
    <field name="name">Rental Agreement</field>
    <field name="model">equipment.rental</field>
    <field name="report_type">qweb-pdf</field>
    <field name="report_name">equipment_rental.report_equipment_rental_agreement</field>
    <field name="report_file">equipment_rental.report_equipment_rental_agreement</field>
    <field name="binding_model_id" ref="model_equipment_rental"/>
    <field name="binding_type">report</field>
    <field name="paperformat_id" ref="paperformat_equipment_rental_agreement"/>
    <field name="print_report_name">'Rental Agreement - %s' % (object.name)</field>
</record>
```

- `ir.actions.report` Odoo-র রিপোর্ট অ্যাকশন মডেল। `name` রিপোর্টের লেবেল; `model` জানায় এটি `equipment.rental` মডেল প্রিন্ট করে।
- `report_type`-এর `qweb-pdf` QWeb টেমপ্লেট রেন্ডার করে PDF তৈরির নির্দেশ দেয়। `report_name`-এ মডিউলের নামসহ টেমপ্লেটের এক্সটার্নাল ID; `report_file` রিপোর্ট ফাইল বা টেমপ্লেটের টেকনিক্যাল নাম।
- `binding_model_id` রিপোর্টটি ভাড়ার মডেলের সঙ্গে যুক্ত করে, ফলে **Print** মেনুতে দেখা যায়। `binding_type` এই সংযোগকে রিপোর্ট হিসেবে চিহ্নিত করে। `paperformat_id` উপরকার পেপার ফরম্যাট বেছে নেয়।
- `print_report_name` ডাউনলোড করা ফাইলের নাম তৈরির এক্সপ্রেশন। `object` প্রিন্ট করা রেকর্ড; `%s`-এর জায়গায় `object.name` বসে। রিপোর্ট অ্যাকশন এক্সপ্রেশনটি মূল্যায়ন করে।

রিপোর্ট অ্যাকশন মূলত **Print** মেনু ও QWeb টেমপ্লেটের মধ্যে সংযোগ।

**কেন অ্যাকশন, পেপার ফরম্যাট ও টেমপ্লেট আলাদা?** অ্যাকশন বলে কোন রেকর্ডে মেনুটি দেখাবে এবং প্রিন্টে কোন টেমপ্লেট চলবে। টেমপ্লেট বলে চুক্তির ভেতরে কী থাকবে। পেপার ফরম্যাট কাগজের মাপ ও মার্জিন ঠিক করে। ফলে A4 মার্জিন বদলাতে ভাড়ার সূত্র বা চুক্তির লেখা বদলাতে হয় না, আর চুক্তিতে নতুন তথ্য দেখাতে **Print** মেনুটি নতুন করে বানাতে হয় না।

## ৫. `report/equipment_rental_templates.xml` — QWeb PDF পৃষ্ঠা

QWeb Odoo-র টেমপ্লেট সিস্টেম। XML এলিমেন্টের সঙ্গে `t-*` অ্যাট্রিবিউট দিয়ে লুপ, শর্ত ও ফিল্ডের মান দেখানোর কাজ হয়। মডিউলটি আলাদা Python PDF লাইব্রেরি ব্যবহার করে না; Odoo রিপোর্ট ইঞ্জিন টেমপ্লেট রেন্ডার করে PDF তৈরি করে।

### ৫.১ টেমপ্লেট ঘোষণা

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <template id="report_equipment_rental_agreement">
```

XML ঘোষণা ও `<odoo>` মূল কাঠামোর অংশ। `<template>` QWeb টেমপ্লেট তৈরি করে। এর এক্সটার্নাল ID `equipment_rental.report_equipment_rental_agreement` রিপোর্ট অ্যাকশনের `report_name`-এর সঙ্গে মেলে।

### ৫.২ স্ট্যান্ডার্ড রিপোর্ট কনটেইনার

```xml
<t t-call="web.html_container">
```

`<t>` QWeb নির্দেশনার এলিমেন্ট। `t-call` অন্য টেমপ্লেট চালায়। `web.html_container` রিপোর্টের জন্য Odoo-র স্ট্যান্ডার্ড HTML কনটেইনার।

```xml
<t t-foreach="docs" t-as="rental">
```

`t-foreach` দিয়ে Odoo রিপোর্ট ইঞ্জিনের দেওয়া `docs` রেকর্ডসেটের ওপর লুপ চলে। `t-as="rental"` প্রতিবার বর্তমান রেকর্ডকে `rental` নাম দেয়। একাধিক ভাড়া প্রিন্ট করলে টেমপ্লেট প্রতিটির জন্য আলাদা পেজ কনটেইনার তৈরি করে।

```xml
<t t-call="web.external_layout">
```

`web.external_layout` Odoo রিপোর্টের কোম্পানির স্ট্যান্ডার্ড হেডার ও ফুটার লেআউট দেয়।

```xml
<div class="page">
```

`page` হলো রিপোর্টের স্ট্যান্ডার্ড CSS ক্লাস; এই `div` পেজ কনটেইনার তৈরি করে।

### ৫.৩ রিপোর্টের শিরোনাম

```xml
<h2 class="text-center">Equipment Rental Agreement</h2>
```

`<h2>` HTML শিরোনাম। `text-center` Bootstrap/Odoo CSS ক্লাস, যা লেখাকে মাঝখানে দেখায়। শিরোনামের লেখা টেমপ্লেটের সরাসরি টেক্সট, Python ভেরিয়েবল নয়।

### ৫.৪ ভাড়ার রেফারেন্স ও স্ট্যাটাস

```xml
<div class="row mt-4 mb-4">
    <div class="col-6">
        <strong>Rental Reference</strong>
        <div t-field="rental.name"/>
    </div>
    <div class="col-6">
        <strong>Status</strong>
        <div t-field="rental.state"/>
    </div>
</div>
```

`row` ও `col-6` Bootstrap-ধাঁচের গ্রিড ক্লাস; প্রতিটি কলাম সারির অর্ধেক নেয়। `mt-4` ও `mb-4` ওপর ও নিচে ফাঁক দেয়। `<strong>` লেবেলকে গাঢ় দেখায়। QWeb-এর `t-field` বর্তমান ভাড়ার `name` ও `state` দেখায়। Odoo ফিল্ডের সংজ্ঞা অনুযায়ী স্ট্যাটাস ফরম্যাট করে। `t-field` QWeb নির্দেশনা, Python সিনট্যাক্স নয়।

### ৫.৫ গ্রাহকের বিবরণ

```xml
<div class="row mb-4">
    <div class="col-6">
        <h4>Customer</h4>
        <div t-field="rental.customer_id"
             t-options='{"widget": "contact",
                         "fields": ["name", "address"],
                         "no_marker": true}'/>
```

দুই অর্ধাংশের সারিতে `<h4>` প্রথম অংশের শিরোনাম দেয়। `t-field="rental.customer_id"` সংযুক্ত গ্রাহক দেখায়। `t-options` ফিল্ড রেন্ডারের কনফিগারেশন। `contact` উইজেটকে `fields` দিয়ে নাম ও ঠিকানা দেখাতে বলা হয়েছে, আর `no_marker` লোকেশন মার্কার লুকায়। ভেতরের JSON-ধাঁচের মান QWeb/Odoo অপশন, সোর্সে আলাদা Python ডিকশনারি নয়।

### ৫.৬ ভাড়ার সময়সীমা

```xml
<div class="col-6">
    <h4>Rental Period</h4>
    <p>
        <strong>Start:</strong>
        <span t-field="rental.start_date"/>
        <br/>
        <strong>End:</strong>
        <span t-field="rental.end_date"/>
        <br/>
        <strong>Duration:</strong>
        <span t-field="rental.duration_days"/>
        <span> day(s)</span>
    </p>
</div>
```

দ্বিতীয় কলামে ভাড়ার সময়সূচি। `t-field` Odoo-র তারিখ ফরম্যাটে শুরু ও শেষ দেখায়; `<br/>` নতুন লাইন দেয়। `duration_days` Python মডেলের হিসাব করা ফিল্ড। শেষের `<span>`-এ দিনের একক বোঝাতে সরাসরি `day(s)` লেখা আছে।

### ৫.৭ সরঞ্জাম ও দামের টেবিল

```xml
<table class="table table-sm table-bordered">
```

CSS ক্লাসগুলো HTML টেবিলে স্ট্যান্ডার্ড স্টাইল, ছোট আকার ও বর্ডার দেয়।

```xml
<thead>
    <tr>
        <th>Equipment</th>
        <th class="text-end">Quantity</th>
        <th class="text-end">Daily Price</th>
        <th class="text-end">Duration</th>
        <th class="text-end">Total</th>
    </tr>
</thead>
```

`<thead>` টেবিলের হেডার, `<tr>` সারি, `<th>` হেডারের সেল। `text-end` সংখ্যার কলামের শিরোনাম ডানে সাজায়।

```xml
<tbody>
    <tr>
        <td><span t-field="rental.equipment_id"/></td>
        <td class="text-end"><span t-field="rental.quantity"/></td>
        <td class="text-end"><span t-field="rental.rental_price"/></td>
        <td class="text-end">
            <span t-field="rental.duration_days"/>
            <span> day(s)</span>
        </td>
        <td class="text-end"><span t-field="rental.total_cost"/></td>
    </tr>
</tbody>
```

`<tbody>`-এ ডেটার সারি এবং `<td>`-এ সাধারণ সেল থাকে। `rental.equipment_id` নির্বাচিত পণ্য, `rental.quantity` সরঞ্জামের সংখ্যা, `rental.rental_price` মুদ্রাসহ দৈনিক ভাড়া, `rental.duration_days` দিনের সংখ্যা ও `rental.total_cost` হিসাব করা মোট দেখায়। মেয়াদের পাশে এককের লেখাও আছে।

মান বর্তমান Odoo রেকর্ড থেকে পড়া হয়। টেমপ্লেট আবার দাম হিসাব করে না; Python-এর হিসাব করা ফিল্ডেই ফল আছে।

### ৫.৮ মোট খরচের সারাংশ

```xml
<div class="row mt-3">
    <div class="col-7"/>
    <div class="col-5">
        <table class="table table-sm">
            <tr>
                <td><strong>Total Rental Cost</strong></td>
                <td class="text-end">
                    <span t-field="rental.total_cost"/>
                </td>
            </tr>
        </table>
    </div>
</div>
```

১২ কলামের গ্রিডে প্রথম ৭ কলাম ফাঁকা ও পরের ৫ কলামে মোট খরচের টেবিল। লেবেলের পাশে একই `total_cost` দেখানো হয়। `t-field` Monetary ফিল্ডের মুদ্রা ও ফরম্যাট অনুসরণ করে।

### ৫.৯ সংশ্লিষ্ট কোটেশন দেখানোর শর্ত

```xml
<div t-if="user.has_group('sales_team.group_sale_salesman') and rental.sale_order_id"
     class="mt-3">
    <strong>Related Quotation:</strong>
    <span t-field="rental.sale_order_id"/>
</div>
```

`t-if` হলো QWeb শর্ত। `user` রিপোর্ট টেমপ্লেটে পাওয়া বর্তমান Odoo ব্যবহারকারী। `user.has_group(...)` দিয়ে Salesperson গ্রুপের সদস্যপদ পরীক্ষা হয় এবং `rental.sale_order_id` দিয়ে কোটেশন যুক্ত আছে কি না দেখা হয়। `and` থাকায় দুটি শর্তই সত্য হতে হবে। `mt-3` ওপরের ফাঁক দেয়। এই শর্ত শুধু রিপোর্টে প্রদর্শন নিয়ন্ত্রণ করে; Sales-এ অনুমতি দেয় না বা সিকিউরিটি রুলের বিকল্প নয়।

### ৫.১০ ঐচ্ছিক নোট

```xml
<div t-if="rental.notes" class="mt-4">
    <h4>Notes and Terms</h4>
    <div t-field="rental.notes"/>
</div>
```

ভাড়ায় নোট থাকলেই এই ব্লক দেখা যায়। `t-field` Notes ফিল্ডের মান দেখায়। শিরোনাম টেমপ্লেটের সরাসরি লেখা।

### ৫.১১ স্বাক্ষরের স্থান

```xml
<div class="row mt-5">
    <div class="col-5">
        <div style="border-top: 1px solid #000;">
            Customer Signature
        </div>
    </div>
    <div class="col-2"/>
    <div class="col-5">
        <div style="border-top: 1px solid #000;">
            Authorized Signature
        </div>
    </div>
</div>
```

মাঝে ফাঁক রেখে দুটি স্বাক্ষরের স্থান তৈরি হয়। ইনলাইন CSS `border-top: 1px solid #000;` কালো অনুভূমিক রেখা আঁকে। পাশে লেখা বোঝায় কে কোথায় স্বাক্ষর করবেন। এটি কেবল প্রিন্টে স্বাক্ষরের জায়গা; ডিজিটাল স্বাক্ষর বা স্বাক্ষরের ছবি সংরক্ষণের ব্যবস্থা নেই।

শেষের `</div>` ও `</t>` পৃষ্ঠা, লেআউট কল, রেকর্ড লুপ ও HTML কনটেইনারের খোলা ট্যাগগুলো বন্ধ করে। তারপর টেমপ্লেট ও Odoo মূল এলিমেন্ট বন্ধ হয়।

## ৬. ভাড়ার রেকর্ডের সঙ্গে PDF-এর সংযোগ

```text
equipment.rental মডেলের Print মেনু
              ↓
ir.actions.report রেকর্ড
              ↓ report_name
QWeb টেমপ্লেট: equipment_rental.report_equipment_rental_agreement
              ↓
Odoo টেমপ্লেটে docs রেকর্ডসেট দেয়
              ↓
QWeb rental.name, rental.customer_id, rental.duration_days,
rental.total_cost ইত্যাদি পড়ে
              ↓
Odoo রিপোর্ট ইঞ্জিন HTML রেন্ডার করে PDF তৈরি করে
```

অ্যাকশনটি `equipment.rental`-এ যুক্ত, `binding_type` হলো `report`, `report_name` টেমপ্লেটের এক্সটার্নাল ID-এর সঙ্গে মেলে এবং টেমপ্লেটটি Python মডেলের ফিল্ড পড়ে। এ কারণেই ভাড়ার পর্দা থেকে রিপোর্টটি পাওয়া যায়।

**ব্যবহারকারীর হাতে কী যায়?** ২–৪ ডিসেম্বর দুইটি জেনারেটর, প্রতি ইউনিটের দৈনিক ভাড়া ৫০.০০ হলে চুক্তিতে মেয়াদ ৩ দিন, পরিমাণ ২ এবং মোট ৩০০.০০ দেখাবে। রিপোর্টে একই সঙ্গে গ্রাহকের বিবরণ, ভাড়ার স্ট্যাটাস, দেওয়া থাকলে নোট, আর হাতে স্বাক্ষরের জায়গা থাকে। QWeb ফর্মে সংরক্ষিত রেকর্ডের মান ব্যবহার করে, তাই দর বা তারিখ বদলে সংরক্ষণের পর আবার প্রিন্ট করলে নতুন হিসাব দেখা যায়। ইতিমধ্যে ডাউনলোড করা PDF বদলায় না। এই PDF ভাড়ার শর্ত নথিভুক্ত করে; এটি ইনভয়েস নয়, এবং প্রিন্ট করলেই স্ট্যাটাস বদলায় না।

## ৭. ইনস্টলেশন ও প্রথমবার ব্যবহার

সার্ভার সেটআপ আপনার পরিবেশের ওপর নির্ভর করে। মডিউলটি Odoo-র স্বাভাবিক অ্যাড-অন প্রক্রিয়ায় ইনস্টল করা যায়।

### ধাপ ১ — অ্যাড-অন ডিরেক্টরিতে মডিউল রাখুন

শুধু ZIP নয়, সম্পূর্ণ `equipment_rental` ফোল্ডারটি এমন ডিরেক্টরিতে রাখুন যা Odoo-র `addons_path`-এ আছে। উদাহরণ:

```text
/opt/odoo/custom-addons/
└── equipment_rental/
    ├── __init__.py
    ├── __manifest__.py
    ├── models/
    ├── security/
    ├── views/
    └── report/
```

উপরের পাথটি উদাহরণ। আপনার Odoo কনফিগারেশনের পাথ আলাদা হলে সেটিই ব্যবহার করুন। এই রিপোজিটরিতে মডিউলটি `custom_addons/equipment_rental`-এ আছে।

### ধাপ ২ — Odoo রিস্টার্ট ও Apps তালিকা রিফ্রেশ করুন

নতুন অ্যাড-অন Odoo-কে খুঁজে পেতে হবে। ডিপ্লয়মেন্টে প্রয়োজন হলে Odoo সার্ভিস বা কনটেইনার রিস্টার্ট করুন। টেকনিক্যাল মেনুর জন্য প্রয়োজন হলে ডেভেলপার মোড চালু করে Apps তালিকা আপডেট করুন।

### ধাপ ৩ — মডিউল ইনস্টল করুন

Apps-এ `Equipment Rental` খুঁজে ইনস্টল করুন। Odoo প্রথমে ম্যানিফেস্টের নির্ভরতা (`base`, `product` ও `sale`) না থাকলে সেগুলো ইনস্টল করে, তারপর মডিউলের Python ও ডেটা ফাইল লোড করে।

ব্যর্থ হলে সার্ভার লগ দেখুন। XML এক্সটার্নাল ID-এর ত্রুটিতে রেফার করা রেকর্ডটি ঠিকমতো লোড হয়েছে কি না এবং নির্ভরতা আছে কি না দেখুন। Python ট্রেসব্যাক থাকলে ইমপোর্ট, সিনট্যাক্স বা মডেলের সংজ্ঞার সমস্যা খুঁজুন।

### ধাপ ৪ — ব্যবহারকারীকে Rental User গ্রুপ দিন

ব্যবহারকারীর অ্যাক্সেস সেটিংস থেকে **Equipment Rental / User** গ্রুপ দিন; না থাকলে ভাড়ার মেনু দেখা যাবে না। **Administrator** গ্রুপ CSV ACL অনুযায়ী মুছে ফেলার অতিরিক্ত অনুমতি পায়। XML বিল্ট-ইন root ও admin ব্যবহারকারীকে ওই গ্রুপে যোগ করে; অন্যদের প্রশাসককে আলাদা করে গ্রুপ দিতে হতে পারে।

### ধাপ ৫ — গ্রাহক ও সরঞ্জাম প্রস্তুত করুন

- গ্রাহকের জন্য একটি Contact তৈরি বা নির্বাচন করুন।
- Odoo Products-এ সরঞ্জামের জন্য একটি পণ্য তৈরি বা নির্বাচন করুন।
- পণ্যের কোম্পানি সেটিং ভাড়ার কোম্পানির সঙ্গে সামঞ্জস্যপূর্ণ কি না দেখুন।

মডিউলটি বিদ্যমান Contacts ও Products ব্যবহার করে; নিজে থেকে এসব গ্রাহক ও পণ্যের রেকর্ড তৈরি করে না।

### ধাপ ৬ — ভাড়ার রেকর্ড তৈরি করুন

**Equipment Rental → Operations → Rentals** খুলে নতুন রেকর্ড তৈরি করুন। গ্রাহক, সরঞ্জাম, শুরু ও শেষের তারিখ, পরিমাণ এবং দৈনিক ভাড়া দিন। প্রয়োজনে কোটেশন ও নোট দিন। Odoo মেয়াদ ও মোট খরচ হিসাব করবে।

### ধাপ ৭ — ভাড়া নিশ্চিত করুন ও ফেরত নথিভুক্ত করুন

- রেকর্ডটি **Draft** অবস্থায় সংরক্ষণ করে **Confirm** চাপুন।
- সরঞ্জাম ফেরত এলে **Mark Returned** চাপুন।
- ফেরত বা বাতিল রেকর্ড সংশোধনের জন্য **Reset to Draft** চাপুন।

প্রতিটি স্ট্যাটাস পরিবর্তন ব্যাকএন্ডে যাচাই হয়।

### ধাপ ৮ — চুক্তি প্রিন্ট করুন

ভাড়ার রেকর্ড খুলে **Print → Rental Agreement** নির্বাচন করুন। Odoo কনফিগার করা খাড়া A4 ফরম্যাটে QWeb রিপোর্টটি PDF হিসেবে রেন্ডার করবে।

## ৮. হাতে পরীক্ষা করার পরিস্থিতি

সোর্সের বর্তমান আচরণ অনুযায়ী প্রত্যাশিত ফল:

| পরিস্থিতি | প্রত্যাশিত ফল |
|---|---|
| গ্রাহক ছাড়া ভাড়া তৈরি | গ্রাহক বাধ্যতামূলক, তাই Odoo প্রত্যাখ্যান করে |
| সরঞ্জাম হিসেবে পণ্য নির্বাচন | রিলেশন একটি বিদ্যমান পণ্যের রেকর্ডকে নির্দেশ করে |
| শেষের তারিখ শুরুর সমান | মেয়াদ ১ দিন |
| শেষের তারিখ শুরুর ২ দিন পরে | মেয়াদ ৩ দিন |
| পরিমাণ ০ | যাচাইয়ের ত্রুটি |
| পরিমাণ ঋণাত্মক | যাচাইয়ের ত্রুটি |
| দৈনিক ভাড়া ঋণাত্মক | যাচাইয়ের ত্রুটি |
| দৈনিক ভাড়া শূন্য | গ্রহণযোগ্য |
| শেষের তারিখ শুরুর আগে | যাচাইয়ের ত্রুটি |
| অন্য গ্রাহকের কোটেশন যুক্ত করা | যাচাইয়ের ত্রুটি |
| তৈরির ইনপুটে সরাসরি `confirmed` দেওয়া | `UserError`; কাস্টম চেকটি মান গ্রহণ করে না |
| Draft → Confirmed | অনুমোদিত |
| Draft → Returned | প্রত্যাখ্যাত |
| Confirmed → Returned | অনুমোদিত |
| Confirmed → Cancelled | অনুমোদিত |
| Returned → Draft | অনুমোদিত |
| Cancelled → Draft | অনুমোদিত |
| শুধু Rental User অনুমতিসহ ভাড়া মুছে ফেলা | ACL অনুমতি দেয় না |
| Rental Administrator দিয়ে ভাড়া মুছে ফেলা | মডিউলের ACL অনুমতি দেয়, তবে প্রযোজ্য রেকর্ড রুল মানতে হয় |
| Rental User গ্রুপ ছাড়া Rentals মেনু খোঁজা | মেনু দেখা যায় না |

### লক্ষণ দেখে কোন স্তর পরীক্ষা করবেন?

| যা দেখা যাচ্ছে | আগে যেখানে দেখবেন |
|---|---|
| মডিউল ইনস্টল আছে, কিন্তু **Rentals** মেনু নেই | ব্যবহারকারীর Equipment Rental গ্রুপ ও মেনুর `groups` |
| মূল মেনুতে অন্য কোম্পানির ভাড়া দেখা যাচ্ছে না | সক্রিয় কোম্পানিগুলো এবং ভাড়ার `company_id`-এর ওপর প্রযোজ্য রেকর্ড রুল |
| মূল মেনুতে ভাড়া দেখা যায়, কোটেশনের **Rentals** তালিকায় দেখা যায় না | ওই ভাড়ার `sale_order_id` এবং স্মার্ট বাটনের ডোমেইন |
| ফর্মে মোট ঠিক, কিন্তু **Rental Agreement** প্রিন্ট হয় না | রিপোর্টের অ্যাকশন, QWeb টেমপ্লেট এবং PDF রেন্ডারের জন্য সার্ভারের `wkhtmltopdf` সেটআপ |

## ৯. সোর্সে যা আছে ও যা নেই

1. **রেফারেন্সের সিকোয়েন্স নেই।** `name`-এর ডিফল্ট অনুবাদযোগ্য `New`। `RENT/2026/001` ফর্মে শুধু নমুনা।
2. **স্টক রিজার্ভেশন বা সরঞ্জামের প্রাপ্যতা যাচাই নেই।** পণ্য, পরিমাণ ও তারিখ রাখা হয়, কিন্তু স্টক পরীক্ষা বা একই সময়ে একাধিক ভাড়া ঠেকানোর ব্যবস্থা নেই।
3. **ইনভয়েস বা পেমেন্ট তৈরি হয় না।** কোড শুধু মোট ভাড়া হিসাব করে।
4. **কাস্টম ওয়েবসাইট বা ফ্রন্টএন্ড নেই।** পর্দাগুলো স্ট্যান্ডার্ড Odoo ব্যাকএন্ড ভিউ।
5. **কাস্টম কন্ট্রোলার বা JavaScript নেই।** ব্রাউজার ও সার্ভারের যোগাযোগ Odoo সামলায়।
6. **স্বাক্ষরের রেখা শুধু প্রিন্টের জন্য।** ডিজিটাল স্বাক্ষরের কার্যপ্রবাহ নেই।
7. **Sales সংযোগ ঐচ্ছিক।** কোটেশন ছাড়াও ভাড়ার রেকর্ড রাখা যায়।
8. **ভিউ ও PDF-এ কোটেশন দেখাতে Salesperson গ্রুপ লাগে।** PDF-এ কোটেশনটি যুক্তও থাকতে হবে। এটি প্রদর্শনের নিয়ম, মডেল-স্তরের অনুমতি নয়।
9. **রেকর্ড রুল কোম্পানিভিত্তিক।** বর্তমান কনটেক্সটের অনুমোদিত কোম্পানির ভাড়াগুলোতেই অ্যাক্সেস থাকে।
10. **সিকিউরিটি XML-এ `noupdate="1"` আছে।** সাধারণ আপগ্রেডে পুরোনো ডেটাবেসে আগের গ্রুপ বা রুলের মান থেকে যেতে পারে।

## ১০. কোন অংশ Python, Odoo, নাকি XML/HTML?

| প্রজেক্টের অংশ | উৎস বা ভূমিকা |
|---|---|
| `class`, `def`, `for`, `if`, `return`, `lambda`, `super()` | Python ভাষা |
| `dict`, `set`, `len`, `max`, `in`, তুলনা ও তারিখ বিয়োগ | Python ভাষা বা অবজেক্ট |
| `models.Model` | Odoo ORM |
| `fields.Char`, `fields.Many2one`, `fields.Date`, `fields.Monetary` | Odoo ORM ফিল্ড ক্লাস |
| `@api.depends`, `@api.constrains`, `@api.model_create_multi` | Odoo ডেকোরেটর |
| `self.env`, `self.env.ref`, `ensure_one`, `sudo`, `filtered` | Odoo ORM বা এনভায়রনমেন্ট API |
| `UserError`, `ValidationError` | Odoo এক্সেপশন |
| `ir.ui.view`, `ir.actions.act_window`, `res.groups`, `ir.rule` | Odoo-র বিল্ট-ইন টেকনিক্যাল মডেল |
| `<form>`, `<list>`, `<field>`, `<button>`, `<menuitem>` | Odoo-র XML ভিউ ও ডেটার ট্যাগ |
| `t-if`, `t-foreach`, `t-field`, `t-call` | Odoo QWeb নির্দেশনা |
| `<div>`, `<table>`, `<span>`, `<p>` ও CSS ক্লাস | ভিউ ও রিপোর্টে ব্যবহৃত HTML/CSS |
| অ্যাক্সেস CSV ফাইল | Odoo-র সিকিউরিটি লোডার যে ডেটা পড়ে |
| ডেটাবেসে তৈরি বা আপডেট এবং ব্রাউজারের RPC | Odoo ফ্রেমওয়ার্ক; এই মডিউলের নিজস্ব কোড নয় |

## ১১. একজন অভিজ্ঞ ডেভেলপার যেভাবে ফিচারটি পড়েন

1. **ডেটা কোন মডেলের?** Python-এ `_name` বা `_inherit` খুঁজুন।
2. **কী কী ফিল্ড আছে?** ফিল্ডের ঘোষণাগুলো পড়ুন।
3. **কোন নিয়ম ডেটা যাচাই করে?** `create`, `write`, `@api.constrains` এবং হিসাবের মেথডগুলো দেখুন।
4. **ব্যবহারকারী কোথায় দেখেন?** XML তালিকা ও ফর্ম ভিউ খুঁজুন।
5. **সেই পর্দা কীভাবে খোলে?** উইন্ডো অ্যাকশন ও মেনু দেখুন।
6. **কার অ্যাক্সেস আছে?** গ্রুপ, ACL CSV এবং রেকর্ড রুল পড়ুন।
7. **বাটন চাপলে কী হয়?** XML বাটনের `name`-এর সঙ্গে Python মেথড মেলান।
8. **আউটপুট কীভাবে প্রিন্ট হয়?** অ্যাকশনের `report_name`-এর সঙ্গে QWeb টেমপ্লেট মেলান।
9. **ব্রাউজার থেকে Python-এ যোগাযোগ কীভাবে হয়?** আলাদা ফ্রন্টএন্ড বা কন্ট্রোলার না থাকলে Odoo-র ওয়েব ক্লায়েন্ট ও RPC স্তর এটি সামলায়।

এই ক্রমে পড়লে ডেটা থেকে নিয়ম, তারপর ইন্টারফেস, অনুমতি ও আউটপুটে পৌঁছানো সহজ হয়।

## ১২. প্রজেক্টের সারাংশ

`equipment_rental` একটি Odoo ব্যাকএন্ড অ্যাপ। এটি ভাড়ার মডেল যোগ করে, বিদ্যমান গ্রাহক ও পণ্যের সঙ্গে ভাড়া যুক্ত করে, ঐচ্ছিক Sales কোটেশনের সংযোগ রাখে, মেয়াদ ও মোট মূল্য হিসাব করে, স্ট্যাটাস পরিবর্তন যাচাই করে, গ্রুপ ও কোম্পানি অনুযায়ী অ্যাক্সেস সীমিত করে, Sales কোটেশনে স্মার্ট বাটন যোগ করে এবং QWeb দিয়ে ভাড়ার চুক্তি PDF হিসেবে প্রিন্ট করে।

একটি Odoo ফিচার শুধু একটি Python ফাইল নয়। মডেলের সংজ্ঞা, ডেটা ফাইল, ভিউ, অ্যাকশন, মেনু, অ্যাক্সেসের নিয়ম ও রিপোর্ট মিলে এটি গঠিত। Odoo ফ্রেমওয়ার্ক এসব অংশ লোড করে এবং ব্রাউজারের ইন্টারফেসকে ব্যাকএন্ড ORM-এর সঙ্গে যুক্ত করে।
