# Equipment Rental — পর্ব ২: ভিউ, মেনু, অ্যাকশন ও Sales ইন্টিগ্রেশন

**প্রযোজ্য সংস্করণ:** Odoo 18.0  
**পাঠক:** Odoo-তে নতুন ডেভেলপার  
**পর্যালোচিত সোর্স:** `custom_addons/equipment_rental`

[পর্ব ১](01_project_structure_and_python_models.bn.md)-এ Python মডেল দেখা হয়েছে। এখানে দেখব Odoo কীভাবে XML থেকে পর্দা তৈরি করে, ব্রাউজারের অনুরোধে Python মেথড কীভাবে চলে এবং Sales কোটেশনে `Rentals` বাটন কীভাবে যোগ হয়।

একই ভাড়ার রেকর্ডে পৌঁছানোর দুটি পথ আছে। অপারেশন দলের সদস্য সব অ্যাক্সেসযোগ্য ভাড়া দেখতে **Equipment Rental → Operations → Rentals** খুলতে পারেন। আর কোনো Sales কোটেশন নিয়ে কাজ করার সময় তার **Rentals** বাটন শুধু সেই কোটেশনের ভাড়াগুলো দেখায়। আলাদা পর্দা বা আলাদা ডেটা না বানিয়ে দুটি পথ একই তালিকা ও ফর্ম ব্যবহার করে।

## ১. Odoo মডিউলে XML

XML একটি মার্কআপ ও কনফিগারেশন ভাষা। এই প্রজেক্টে ভিউ, অ্যাকশন, মেনু, সিকিউরিটি গ্রুপ ও রিপোর্টের সংজ্ঞার মতো Odoo রেকর্ড বর্ণনা করতে XML ব্যবহার করা হয়েছে। এটি Python মডেলের বিকল্প নয়; মডেলটি ব্যবহারকারীর সামনে কীভাবে দেখাতে ও ব্যবহার করতে হবে তা বলে।

সাধারণত পর্দা থেকে সার্ভারে যাওয়ার ধাপগুলো এমন:

```text
ব্যবহারকারী মেনুতে ক্লিক করেন
              ↓
উইন্ডো অ্যাকশন (ir.actions.act_window)
              ↓
Odoo মডেলের তালিকা / ফর্ম ভিউ লোড করে
              ↓
Odoo ওয়েব ক্লায়েন্ট ব্রাউজারে পর্দা দেখায়
              ↓
ব্যবহারকারী বাটন চাপেন / ফর্ম সংরক্ষণ করেন
              ↓
Odoo-র RPC অনুরোধ সার্ভারে পৌঁছায়
              ↓
ORM Python মডেলের মেথড চালায়
```

ব্রাউজার উপস্থাপনার স্তর। ব্যবসায়িক নিয়মের মূল সংজ্ঞা ব্যাকএন্ডের Python মডেলেই থাকে।

## ২. `views/equipment_rental_views.xml`

এই ফাইলে একটি তালিকা ভিউ, একটি ফর্ম ভিউ এবং মডেলটি খোলার উইন্ডো অ্যাকশন সংজ্ঞায়িত আছে। বাইরের কাঠামো:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    ...
</odoo>
```

প্রথম লাইনটি XML সংস্করণ 1.0 ও UTF-8 এনকোডিং ঘোষণা করে। `<odoo>` হলো ডেটা ফাইলের মূল এলিমেন্ট। এর ভেতরের `<record>` দিয়ে Odoo ডেটাবেসে রেকর্ড তৈরি বা আপডেট করে।

### ২.১ তালিকা ভিউয়ের রেকর্ড

```xml
<record id="view_equipment_rental_list" model="ir.ui.view">
```

`<record>` ডেটা লোডারকে একটি ডেটাবেস রেকর্ড তৈরি বা আপডেট করতে বলে। `id="view_equipment_rental_list"` এই মডিউলের এক্সটার্নাল ID, যা অন্য রেকর্ড বা কোড থেকে রেফার করা যায়। `model="ir.ui.view"` মানে রেকর্ডটি Odoo-র বিল্ট-ইন ভিউ মডেলের অন্তর্ভুক্ত।

```xml
<field name="name">equipment.rental.list</field>
<field name="model">equipment.rental</field>
```

প্রথম ফিল্ডটি ভিউয়ের টেকনিক্যাল নাম। দ্বিতীয়টি জানায় ভিউটি Python-এ সংজ্ঞায়িত `equipment.rental` মডেল দেখায়। এগুলো `ir.ui.view`-এর ফিল্ড, ভাড়ার নিজস্ব ফিল্ড নয়।

```xml
<field name="arch" type="xml">
```

`arch`-এর অর্থ architecture: ভিউয়ের কাঠামো। `type="xml"` Odoo-কে ভেতরের অংশ XML হিসেবে ব্যাখ্যা করতে বলে।

### ২.২ `<list>` এলিমেন্ট

```xml
<list string="Equipment Rentals"
      decoration-muted="state == 'cancelled'"
      decoration-success="state == 'returned'"
      decoration-info="state == 'confirmed'">
```

`<list>` Odoo 18-এর তালিকা বা টেবিল ভিউ; `string` তার শিরোনাম। `decoration-muted`, `decoration-success` এবং `decoration-info`-এর শর্ত সত্য হলে সারির স্টাইল বদলায়। `state` হলো Python মডেলের ফিল্ড। এগুলো Odoo ভিউ সিস্টেমের এক্সপ্রেশন; ব্রাউজারে নির্বিচারে Python কোড চালায় না।

সক্রিয় থিম অনুযায়ী বাতিল সারি ম্লান, ফেরত সারি সবুজ ধরনের এবং নিশ্চিত সারি নীল ধরনের দেখায়।

### ২.৩ তালিকার কলাম

```xml
<field name="name"/>
<field name="customer_id"/>
<field name="equipment_id"/>
```

প্রতিটি `<field>` মডেলের একটি ফিল্ডকে কলাম হিসেবে দেখায়। এই নামগুলো `equipment.rental`-এ থাকতে হবে।

```xml
<field name="sale_order_id"
       optional="show"
       groups="sales_team.group_sale_salesman"/>
```

সংযুক্ত Sales কোটেশন দেখায়। `optional="show"`-এর কারণে কলামটি ডিফল্টে দেখা যায়, তবে ব্যবহারকারী ঐচ্ছিক কলামের সেটিং থেকে লুকাতে পারেন। `groups` অনুযায়ী শুধু Odoo-র বিল্ট-ইন Salesperson গ্রুপের (`sales_team.group_sale_salesman`) সদস্যরা কলামটি দেখতে পান।

```xml
<field name="start_date"/>
<field name="end_date"/>
<field name="quantity"/>
<field name="duration_days"/>
```

এগুলো ভাড়ার তারিখ, পরিমাণ ও হিসাব করা মেয়াদ দেখায়।

```xml
<field name="currency_id" column_invisible="True"/>
```

`column_invisible` কলামটি লুকায়, কিন্তু ফিল্ডটি ভিউয়ে রাখে। ফলে মুদ্রাভিত্তিক উইজেট `total_cost` সঠিক মুদ্রায় দেখাতে পারে।

```xml
<field name="total_cost" sum="Total"/>
```

মোট খরচের কলাম। `sum="Total"` তালিকার সমষ্টি বা ফুটারে মোট দেখাতে বলে, যেখানে Odoo সেই সুবিধা দেয়। ভিন্ন মুদ্রার রেকর্ড একসঙ্গে দেখলে এই যোগফলকে মুদ্রা রূপান্তর করা মোট ধরে নেওয়া উচিত নয়।

```xml
<field name="state"
       widget="badge"
       decoration-info="state == 'draft'"
       decoration-primary="state == 'confirmed'"
       decoration-success="state == 'returned'"
       decoration-danger="state == 'cancelled'"/>
```

`widget="badge"` স্ট্যাটাসকে সাধারণ টেক্সটের বদলে ব্যাজ হিসেবে দেখায়। `decoration-*` আলাদা স্ট্যাটাসের জন্য আলাদা স্টাইল দেয়। সম্ভাব্য মানগুলো Python-এর Selection ফিল্ড থেকে আসে।

শেষের `</list>`, `</field>` ও `</record>` খোলা এলিমেন্ট বন্ধ করে। XML ট্যাগ সঠিক ক্রমে নেস্ট করতে হয়।

**কেন তালিকা ও ফর্ম দুটোই আছে?** দিনের কাজ দেখার সময় অপারেশন দলকে প্রতিটি রেকর্ড না খুলেই গ্রাহক, তারিখ, স্ট্যাটাস ও খরচ মিলিয়ে দেখতে হয়। তালিকা ও স্ট্যাটাস ব্যাজ সেই কাজ সহজ করে। আর ভাড়ার তথ্য বদলানো, নোট লেখা বা ফেরত নথিভুক্ত করার জন্য আলাদা করে একটি রেকর্ডের ফর্ম খোলা হয়। ব্যাজের রং কাজের অবস্থা বোঝায়; রং নিজে কোনো নিয়ম প্রয়োগ করে না।

## ৩. ফর্ম ভিউয়ের রেকর্ড

```xml
<record id="view_equipment_rental_form" model="ir.ui.view">
    <field name="name">equipment.rental.form</field>
    <field name="model">equipment.rental</field>
    <field name="arch" type="xml">
```

এটি দ্বিতীয় `ir.ui.view` রেকর্ড। মডেল আবারও `equipment.rental`, কিন্তু কাঠামোটি তালিকার বদলে ফর্মের।

### ৩.১ ফর্ম ও হেডার

```xml
<form string="Equipment Rental">
    <header>
```

`<form>` একটি রেকর্ড দেখা বা সম্পাদনার পর্দা। `string` শিরোনাম দেয়। `<header>`-এ সাধারণত স্ট্যাটাস ও কার্যপ্রবাহের বাটন থাকে।

### ৩.২ `Confirm` বাটন

```xml
<button name="action_confirm" type="object" string="Confirm"
        class="btn-primary" invisible="state != 'draft'"/>
```

- `<button>` ফর্মে বাটন তৈরি করে। `string="Confirm"` পর্দার লেবেল।
- `name="action_confirm"` বর্তমান মডেলের Python মেথডের নাম। `type="object"` Odoo-কে বর্তমান রেকর্ডসেটে `EquipmentRental.action_confirm()` ডাকতে বলে।
- `class="btn-primary"` প্রধান বাটনের স্টাইল দেয়। `invisible="state != 'draft'"` শুধু Draft রেকর্ডে বাটন দেখায়। `state` বর্তমান ভাড়ার ফিল্ড।

ব্রাউজারে Python মেথডটি থাকে না। ক্লিক করলে ওয়েব ক্লায়েন্ট অনুরোধ পাঠায় এবং সার্ভার মেথডটি চালায়।

### ৩.৩ `Mark Returned` বাটন

```xml
<button name="action_return" type="object" string="Mark Returned"
        class="btn-primary" invisible="state != 'confirmed'"/>
```

ভাড়ায় `action_return()` ডাকে। স্ট্যাটাস `Confirmed` হলেই দেখা যায়।

### ৩.৪ `Cancel` বাটন

```xml
<button name="action_cancel" type="object" string="Cancel"
        invisible="state in ('returned', 'cancelled')"/>
```

`action_cancel()` ডাকে। `state in (...)` এক্সপ্রেশন দেওয়া মানগুলোর মধ্যে বর্তমান স্ট্যাটাস আছে কি না দেখে। `Returned` বা `Cancelled` হলে বাটন লুকানো হয়।

### ৩.৫ `Reset to Draft` বাটন

```xml
<button name="action_reset_to_draft" type="object"
        string="Reset to Draft"
        invisible="state not in ('returned', 'cancelled')"/>
```

`action_reset_to_draft()` ডাকে। কেবল `Returned` বা `Cancelled` রেকর্ডে দেখা যায়।

`invisible` শর্ত ব্যবহারকারীর জন্য অপ্রযোজ্য বাটন লুকায়। এটি সার্ভারের নিয়ম নয়; অনুমোদিত স্ট্যাটাস পরিবর্তন যাচাই করে Python-এর `write()` ওভাররাইড।

**কেন শুধু প্রযোজ্য বাটন দেখানো হয়?** নতুন ভাড়ায় অপারেটরের সামনে `Confirm` ও `Cancel` থাকাই যথেষ্ট; ভাড়া নিশ্চিত হওয়ার আগে `Mark Returned` দেখালে এমন কাজের ইঙ্গিত দেয় যা এখনও করা যায় না। নিশ্চিত করার পর বাটন বদলায়, যাতে পরের কাজটি বোঝা যায়। একই নিয়ম সার্ভারেও থাকায় ফর্ম ছাড়া অন্য কোনো পথ দিয়ে আপডেট হলেও `Draft` থেকে সরাসরি `Returned` করা যায় না।

### ৩.৬ স্ট্যাটাস বার

```xml
<field name="state" widget="statusbar"
       statusbar_visible="draft,confirmed,returned,cancelled"/>
```

`widget="statusbar"`-এ `state` স্ট্যাটাস বার হিসেবে দেখা যায়। `statusbar_visible`-এর মানগুলো Python Selection ফিল্ডে সংরক্ষিত কী-গুলোর সঙ্গে মিলতে হবে।

### ৩.৭ ফর্মের মূল অংশ

```xml
<sheet>
```

`<sheet>` Odoo ফর্মের মূল কনটেন্টের জন্য স্ট্যান্ডার্ড লেআউট কনটেইনার।

### ৩.৮ ভাড়ার শিরোনাম ও রেফারেন্স

```xml
<div class="oe_title">
    <label for="name"/>
    <h1>
        <field name="name" placeholder="e.g. RENT/2026/001"/>
    </h1>
</div>
```

`<div>` HTML-ধাঁচের লেআউট এলিমেন্ট। `oe_title` মূল শিরোনামের CSS ক্লাস। `<label for="name"/>` ফিল্ডটির লেবেল দেখায়; `<h1>` লেখাকে বড় শিরোনাম হিসেবে দেখায় এবং `<field name="name"/>` মডেলের রেফারেন্স দেখায়। `placeholder` শুধু খালি ঘরে দেখা ইঙ্গিত; এটি সিকোয়েন্স তৈরি বা নিজে থেকে মান সংরক্ষণ করে না।

### ৩.৯ দুই কলামের গ্রুপ

```xml
<group>
    <group string="Rental Details">
        ...
    </group>
    <group string="Schedule and Totals">
        ...
    </group>
</group>
```

`<group>` ও তার ভেতরের গ্রুপগুলো ফর্মকে বিভাগ বা কলামে সাজায়। `string` বিভাগগুলোর শিরোনাম। প্রথমটিতে গ্রাহক, সরঞ্জাম, কোটেশন, পরিমাণ ও ভাড়ার হার; দ্বিতীয়টিতে তারিখ ও হিসাবের ফল থাকে।

### ৩.১০ গ্রাহকের ফিল্ড

```xml
<field name="customer_id"
       options="{'no_create_edit': True}"/>
```

`customer_id` হলো `res.partner`-এর `Many2one`। `options` ফিল্ডের উইজেটে কনফিগারেশন পাঠায়। `no_create_edit: True` ড্রপডাউন থেকে **Create and Edit…** বিকল্পটি বন্ধ করে। এটি সব ধরনের দ্রুত তৈরি বা অন্য পর্দা থেকে Contact ব্যবস্থাপনা বন্ধ করে না।

### ৩.১১ সরঞ্জামের ফিল্ড

```xml
<field name="equipment_id"/>
```

`equipment_id`-এর `Many2one` সিলেক্টরে একটি `product.product` রেকর্ড সরঞ্জাম হিসেবে বেছে নেওয়া যায়।

### ৩.১২ Sales কোটেশনের ফিল্ড

```xml
<field name="sale_order_id"
       domain="[('partner_id', '=', customer_id),
                ('state', 'in', ['draft', 'sent'])]"
       context="{'default_partner_id': customer_id}"
       groups="sales_team.group_sale_salesman"/>
```

- ঐচ্ছিক `sale_order_id`-এর `domain` অনুযায়ী কোটেশনের `partner_id` বর্তমান ফর্মের `customer_id`-এর সমান এবং কোটেশনের `state` হয় `draft` বা `sent`।
- `context`-এর `default_partner_id` দিয়ে এই রিলেশন থেকে নতুন Sales ফর্ম খোলা হলে, সেই প্রক্রিয়ায় সমর্থন থাকলে, বর্তমান ভাড়ার গ্রাহক ডিফল্ট হিসেবে আসে।
- `groups` এই ফিল্ডটি শুধু বিল্ট-ইন Salesperson গ্রুপকে দেখায়।

ডোমেইনটি শুধু ফর্মে বাছাইয়ের তালিকা সীমিত করে। ব্যাকএন্ডে `_check_quotation_customer()` গ্রাহকের অমিল আটকায়; যুক্ত Sales রেকর্ডের স্ট্যাটাস অবশ্যই `draft` বা `sent` হতে হবে—এমন ব্যাকএন্ড নিয়ম এই মডিউলে নেই।

**এতে ব্যবহারকারীর কী সুবিধা?** জেনারেটর ভাড়ার গ্রাহক নির্বাচন করলেই ড্রপডাউনে অন্য গ্রাহকের কোটেশন খুঁজতে হয় না। পরে ভাড়ার গ্রাহক বদলালে আগের সংযুক্ত কোটেশনটি নতুন গ্রাহকের সঙ্গে না মিললে সার্ভার সংরক্ষণ করতে দেবে না। আবার কোটেশন নিশ্চিত হয়ে Sales অর্ডার হলে বিদ্যমান ভাড়ার সংযোগ শুধু এই ডোমেইনের কারণে উঠে যায় না: নতুন করে বাছাই করা আর পুরোনো সংযোগ রাখা দুটি আলাদা বিষয়।

### ৩.১৩ পরিমাণ ও দৈনিক ভাড়া

```xml
<field name="quantity"/>
<field name="rental_price"/>
```

Python-এ ঘোষিত ইনপুট দুটো দেখায়। মডেলের কনস্ট্রেইন্ট শূন্য বা ঋণাত্মক পরিমাণ এবং ঋণাত্মক দৈনিক ভাড়া প্রত্যাখ্যান করে।

### ৩.১৪ তারিখ ও হিসাব করা মান

```xml
<field name="start_date"/>
<field name="end_date"/>
<field name="duration_days" readonly="1"/>
<field name="currency_id" invisible="1"/>
<field name="total_cost" readonly="1"/>
```

প্রথম দুই ফিল্ডে ভাড়ার সময়সীমা দেওয়া যায়। Python-এ হিসাব হয় বলে `duration_days` ও `total_cost` ফর্মে শুধু পড়া যায়। `currency_id` পর্দায় লুকানো, তবে মুদ্রার উইজেটের জন্য ভিউয়ে থাকে। `readonly` ও `invisible` ভিউয়ের অ্যাট্রিবিউট; মডেলের আসল আচরণ নির্ধারণ করে Python ফিল্ড ও ORM।

### ৩.১৫ কোম্পানির ফিল্ড

```xml
<field name="company_id"
       groups="base.group_multi_company"/>
```

শুধু Odoo-র বিল্ট-ইন মাল্টি-কোম্পানি গ্রুপের ব্যবহারকারীদের কোম্পানির ফিল্ড দেখায়। ডিফল্ট বর্তমান সক্রিয় কোম্পানি; মুদ্রা সেই কোম্পানির সেটিং অনুসরণ করে।

### ৩.১৬ অতিরিক্ত নোট

```xml
<group string="Additional Information">
    <field name="notes"
           placeholder="Rental terms or internal notes..."/>
</group>
```

ঐচ্ছিক নোটের জন্য আলাদা বিভাগ। প্লেসহোল্ডার শুধু নির্দেশনা; লেখা সংরক্ষিত হয় Python মডেলের `notes` Text ফিল্ডে। বাকি ক্লোজিং ট্যাগগুলো `sheet`, ফর্ম, আর্কিটেকচার ফিল্ড ও রেকর্ড বন্ধ করে।

## ৪. উইন্ডো অ্যাকশন

```xml
<record id="action_equipment_rental" model="ir.actions.act_window">
    <field name="name">Equipment Rentals</field>
    <field name="res_model">equipment.rental</field>
    <field name="view_mode">list,form</field>
    <field name="help" type="html">
        <p class="o_view_nocontent_smiling_face">
            Create your first equipment rental
        </p>
        <p>
            Track the customer, equipment, rental period, price, and status.
        </p>
    </field>
</record>
```

- `ir.actions.act_window` মডেলের ভিউ খোলার জন্য Odoo-র বিল্ট-ইন মডেল। মেনু ও Python-এর `env.ref()` এক্সটার্নাল ID `action_equipment_rental` ব্যবহার করে।
- `name` অ্যাকশনের শিরোনাম। `res_model` কোন মডেল খুলবে তা বলে। `view_mode`-এর `list,form` তালিকা ও ফর্মের ক্রম ও ধরন দেয়।
- `help` খালি তালিকায় সহায়ক বার্তা দেখায়। `type="html"` অংশটিকে HTML হিসেবে লোড করে। `<p>` অনুচ্ছেদ এবং `o_view_nocontent_smiling_face` খালি পর্দার জন্য Odoo-র CSS ক্লাস।

**কেন মেনু, অ্যাকশন ও ভিউ আলাদা?** মেনু বলে কোথায় ক্লিক করতে হবে, অ্যাকশন বলে কোন রেকর্ডের পর্দা খুলতে হবে, আর ভিউ বলে সেই পর্দায় কী দেখাবে। এভাবে Sales স্মার্ট বাটন নতুন ভিউ না বানিয়েই একই অ্যাকশন ব্যবহার করতে পারে। শুধু খোলার সময় `domain` দিয়ে বিদ্যমান রেকর্ডের তালিকা সীমিত করে, আর `context` দিয়ে নতুন রেকর্ডের ডিফল্ট দেয়।

## ৫. `views/equipment_rental_menus.xml`

মেনু Odoo-র নেভিগেশন ব্যবস্থার রেকর্ড। নিচে XML ঘোষণা ও মূল এলিমেন্ট দিয়ে ফাইল শুরু হয়েছে:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
```

### ৫.১ মূল মেনু

```xml
<menuitem id="menu_equipment_rental_root"
          name="Equipment Rental"
          sequence="30"
          groups="equipment_rental.group_rental_user"/>
```

`<menuitem>` মেনু রেকর্ড তৈরির Odoo শর্টকাট। `id` এক্সটার্নাল ID, `name` পর্দার লেবেল এবং `sequence` অন্যান্য মেনুর তুলনায় অবস্থান নির্ধারণ করে। `groups` অনুযায়ী মেনুটি কাস্টম Rental User গ্রুপের সদস্যদের জন্য।

### ৫.২ `Operations` সাবমেনু

```xml
<menuitem id="menu_equipment_rental_operations"
          name="Operations"
          parent="menu_equipment_rental_root"
          sequence="10"
          groups="equipment_rental.group_rental_user"/>
```

`parent` মূল মেনুর এক্সটার্নাল ID নির্দেশ করে। `Operations` সাবমেনুতেও Rental User গ্রুপ লাগে।

### ৫.৩ `Rentals` মেনু আইটেম

```xml
<menuitem id="menu_equipment_rental"
          name="Rentals"
          parent="menu_equipment_rental_operations"
          action="action_equipment_rental"
          sequence="10"
          groups="equipment_rental.group_rental_user"/>
```

`Rentals` থাকে `Operations`-এর অধীনে। `action` ভাড়া ভিউ ফাইলের উইন্ডো অ্যাকশন নির্দেশ করে। ক্লিক করলে ভাড়ার তালিকা বা ফর্ম খোলে। এখানেও একই গ্রুপ শর্ত প্রযোজ্য। মেনুর পথ:

```text
Equipment Rental
└── Operations
    └── Rentals
```

## ৬. `views/sale_order_views.xml` — Sales ফর্মে পরিবর্তন

বিদ্যমান Sales কোটেশন বা অর্ডারের ফর্মে এই ফাইলটি একটি স্মার্ট বাটন যোগ করে।

### ৬.১ ইনহেরিটেড ভিউ রেকর্ড

```xml
<record id="view_order_form_inherit_equipment_rental" model="ir.ui.view">
    <field name="name">sale.order.form.inherit.equipment.rental</field>
    <field name="model">sale.order</field>
    <field name="inherit_id" ref="sale.view_order_form"/>
```

এটি এক্সটার্নাল ID ও টেকনিক্যাল নামসহ একটি `ir.ui.view` রেকর্ড, যার মডেল `sale.order`। `inherit_id` Odoo-র `sale` মডিউলের `sale.view_order_form`-কে নির্দেশ করে। ম্যানিফেস্টের নির্ভরতা নিশ্চিত করে যে সম্প্রসারণ লোডের আগেই Sales ইনস্টল আছে। ইনহেরিট্যান্সের সুবিধা হলো পুরো Sales ফর্ম কপি বা বদলে না দিয়েই সেখানে কিছু যোগ করা যায়।

### ৬.২ আর্কিটেকচার ও XPath

```xml
<field name="arch" type="xml">
    <xpath expr="//div[@name='button_box']" position="inside">
```

`arch`-এ পরিবর্তনের নির্দেশনা থাকে। `<xpath>` প্যারেন্ট ভিউয়ের কোন অংশে পরিবর্তন হবে তা নির্ধারণ করে। `expr="//div[@name='button_box']"`, `name="button_box"`-সহ `div` খোঁজে। `position="inside"` নতুন অংশ ওই এলিমেন্টের ভেতর বসায়। Sales ফর্মে স্মার্ট বাটনগুলো এই বাটন বক্সে থাকে।

### ৬.৩ স্মার্ট বাটন

```xml
<button name="action_view_rentals"
        type="object"
        class="oe_stat_button"
        icon="fa-calendar"
        groups="equipment_rental.group_rental_user">
```

`name="action_view_rentals"` হলো `sale.order` মডেলের Python মেথড। `type="object"` বর্তমান অর্ডারে মেথডটি চালায়। `oe_stat_button` স্মার্ট বা স্ট্যাট বাটনের CSS ক্লাস। `icon="fa-calendar"` ক্যালেন্ডারের আইকন দেখায়। `groups` বাটনটি Rental User গ্রুপের সদস্যদের মধ্যে সীমিত রাখে।

### ৬.৪ স্মার্ট বাটনের ভাড়ার সংখ্যা

```xml
<field name="rental_count"
       widget="statinfo"
       string="Rentals"/>
```

Sales মডেলে যোগ করা `rental_count` এখানে দেখানো হয়। `statinfo` উইজেট সংখ্যাটি স্মার্ট বাটনে বসায়; লেবেল `Rentals`। ক্লিক করলে `SaleOrder.action_view_rentals()` বর্তমান কোটেশনে সীমিত ডোমেইন ও নতুন ভাড়ার ডিফল্টসহ অ্যাকশন ফেরত দেয়। শেষে বাটন, XPath, আর্কিটেকচার ও রেকর্ডের ট্যাগ বন্ধ হয়।

## ৭. কোটেশন থেকে ভাড়া: শুরু থেকে শেষ

1. Sales ব্যবহারকারী ব্রাউজারে একটি কোটেশন খোলেন। Rental User গ্রুপে থাকলে ইনহেরিটেড ফর্মে `Rentals` বাটন ও `rental_ids` থেকে হিসাব করা সংখ্যা দেখা যায়।
2. ব্যবহারকারী `Rentals` চাপলে ওয়েব ক্লায়েন্ট সার্ভারে `action_view_rentals` মেথড চালানোর অনুরোধ পাঠায়।
3. মেথডটি `ensure_one()` দিয়ে একটি রেকর্ড নিশ্চিত করে, বিদ্যমান উইন্ডো অ্যাকশন পড়ে এবং বর্তমান কোটেশন দিয়ে ডোমেইন বসায়।
4. কনটেক্সটে কোটেশন, গ্রাহক ও কোম্পানির ডিফল্ট যোগ করে অ্যাকশন ফেরত দেয়।
5. ওয়েব ক্লায়েন্ট ওই কোটেশনের ভাড়ার তালিকা খোলে। সেখান থেকে নতুন ভাড়া তৈরি করলে ডিফল্টগুলো ফর্মে বসতে পারে।

ধরুন, একটি কোটেশনে এখনও কোনো ভাড়া নেই। স্মার্ট বাটনে সংখ্যা `0` এবং খুললে তালিকা খালি থাকবে। সেখান থেকেই জেনারেটরের ভাড়া তৈরি করলে একই কোটেশন, গ্রাহক ও কোম্পানি আবার হাতে বাছতে হয় না। রেকর্ড সংরক্ষণের পর সেটি ওই কোটেশনের তালিকায় পড়ে। ডিফল্ট মান ব্যবহারকারীকে সাহায্য করে, কিন্তু সেগুলো যাচাইয়ের বিকল্প নয়; তালিকার ডোমেইনও ব্যবহারকারীকে নতুন অ্যাক্সেস দেয় না।

## ৮. UI ফিল্টার ও ব্যাকএন্ড নিয়মের পার্থক্য

- XML-এর `domain` দিয়ে ফর্মে বর্তমান গ্রাহকের প্রযোজ্য কোটেশনগুলো বেছে নিতে সুবিধা হয়। Python-এর `@api.constrains` ফর্মের বাইরে আপডেট হলেও কোটেশন ও গ্রাহকের অমিল প্রত্যাখ্যান করে।
- XML-এর `invisible` অপ্রযোজ্য স্ট্যাটাস বাটন লুকায়। অনুমোদিত স্ট্যাটাস পরিবর্তনের নিয়ম চালায় Python-এর `write()`।

ইন্টারফেসের শর্ত ব্যবহার সহজ করে; ব্যবসায়িক ডেটা যাচাইয়ের জন্য সার্ভারের নিয়ম লাগে।

## ৯. `Save` চাপলে কী হয়?

XML ফর্ম SQL লেখে না বা সরাসরি কোনো ডেটাবেসে সংযুক্ত হয় না। Odoo-র ওয়েব ক্লায়েন্ট ফর্মের মান পাঠানোর উপযোগী করে RPC দিয়ে সার্ভারে পাঠায়। ORM মডেলের নিয়ম প্রয়োগ করে Odoo-র ডেটাবেস স্তরে ডেটা সংরক্ষণ করে। এই মডিউলে ওই অনুরোধ পাঠানোর কাস্টম JavaScript বা কন্ট্রোলার নেই; Odoo নিজেই ব্যবস্থা করে।

## ১০. সারাংশ

- XML ভিউ বলে কোন ফিল্ড, বাটন, লেবেল ও বিভাগ দেখাবে। উইন্ডো অ্যাকশন মডেল ও ভিউ খোলে; মেনু সেখানে যাওয়ার পথ দেয়।
- `type="object"` বাটন Python মেথড ডাকে। ভিউ ইনহেরিট্যান্সে পুরোনো Sales ফর্মে স্মার্ট বাটন যোগ হয়।
- ডোমেইন UI-তে বাছাই সীমিত করে; Python কনস্ট্রেইন্ট ডেটা যাচাই করে। Odoo-র ওয়েব ক্লায়েন্ট ব্রাউজার ও সার্ভারের যোগাযোগ সামলায়।

গ্রুপ, অনুমতি, PDF ও ইনস্টলেশনের জন্য দেখুন [পর্ব ৩](03_security_reports_and_practical_walkthrough.bn.md)।
