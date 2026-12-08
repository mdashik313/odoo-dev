# Equipment Rental — Part 3: Security, PDF Reports, Installation, and Developer Walkthrough

**Target:** Odoo 18.0  
**Audience:** Beginner Odoo developers  
**Source reviewed:** The uploaded `equipment_rental` module

This part explains the security files, report files, how to install and try the module, and how the complete feature works together.

## 1. Security in Odoo: three separate layers

The project uses three related but different security mechanisms:

1. **Groups** decide which users belong to a role, such as Rental User or Rental Administrator.
2. **Access Control Lists (ACLs)** decide whether a group can read, create, update, or delete records of a model.
3. **Record rules** restrict which records a user can access after model-level access has been granted.

A menu's `groups` attribute and a view field's `groups` attribute control visibility in the interface. They are not replacements for ACLs or record rules. Hiding a menu does not, by itself, secure a model against backend access.

## 2. `security/equipment_rental_security.xml`

### 2.1 XML wrapper and data block

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">
```

- The first line is the XML declaration.
- `<odoo>` is the root for Odoo data files.
- `<data>` groups records loaded by the Odoo data loader.
- `noupdate="1"` means Odoo normally does not overwrite these records during a regular module upgrade after they have been created. This is commonly used for configuration that administrators may customize. It also means code changes to these records may not automatically update existing databases unless the data is deliberately updated.

### 2.2 Module category

```xml
<record id="module_category_equipment_rental" model="ir.module.category">
    <field name="name">Equipment Rental</field>
    <field name="description">Manage equipment rental requests and agreements.</field>
    <field name="sequence">30</field>
</record>
```

- Creates a record in Odoo's built-in `ir.module.category` model.
- `id` is the external ID.
- `name` is the category name shown in access/group configuration.
- `description` explains what the category is for.
- `sequence` controls its ordering in the relevant interface.

The category groups related permissions together in Odoo's user/group settings.

### 2.3 Rental User group

```xml
<record id="group_rental_user" model="res.groups">
    <field name="name">User</field>
    <field name="category_id" ref="module_category_equipment_rental"/>
    <field name="implied_ids" eval="[(4, ref('base.group_user'))]"/>
</record>
```

- Creates a record in Odoo's built-in `res.groups` model.
- `name` is the group label.
- `category_id` links the group to the category created above.
- `ref="module_category_equipment_rental"` references that category by external ID.
- `implied_ids` configures groups implied by this group.
- `eval` tells Odoo to evaluate the value as an expression while loading the data.
- `[(4, ref('base.group_user'))]` is an Odoo relational command. Command `4` means link an existing record to a Many2many relation. Here it links the built-in Internal User group.

The intended result is that a Rental User is also an Odoo internal user.

### 2.4 Rental Administrator group

```xml
<record id="group_rental_manager" model="res.groups">
    <field name="name">Administrator</field>
    <field name="category_id" ref="module_category_equipment_rental"/>
    <field name="implied_ids" eval="[(4, ref('group_rental_user'))]"/>
    <field name="users"
           eval="[(4, ref('base.user_root')), (4, ref('base.user_admin'))]"/>
</record>
```

- Creates another `res.groups` record.
- Its visible name is Administrator.
- It belongs to the Equipment Rental category.
- It implies the Rental User group, so a manager also receives the user group's permissions.
- The `users` field links the root and admin users to this group using command `4`.
- `base.user_root` and `base.user_admin` are external IDs supplied by Odoo's base module.

The source explicitly adds those two built-in users to the group. It does not automatically add every user with an “administrator” title or every person who installs the module.

### 2.5 Multi-company record rule

```xml
<record id="rule_equipment_rental_company" model="ir.rule">
    <field name="name">Equipment Rental: allowed companies</field>
    <field name="model_id" ref="model_equipment_rental"/>
    <field name="domain_force">[('company_id', 'in', company_ids)]</field>
    <field name="groups" eval="[(4, ref('group_rental_user'))]"/>
</record>
```

- Creates a record in Odoo's built-in `ir.rule` model.
- `name` is the readable rule name.
- `model_id` points to the generated external ID for the `equipment.rental` model. Odoo creates model external IDs such as `model_equipment_rental` for registered models.
- `domain_force` is the record filter applied by Odoo.
- `[('company_id', 'in', company_ids)]` means the rental's company must be one of the companies allowed in the current user's company context.
- `groups` links this rule to the Rental User group.

This is a record-level restriction. A user may have read access to the model but still see only rentals in allowed companies.

The closing `</data>` and `</odoo>` tags close the data block and root element.

## 3. `security/ir.model.access.csv` — model CRUD permissions

CSV means comma-separated values. Odoo reads this file as access-control records.

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_equipment_rental_user,equipment.rental.user,model_equipment_rental,equipment_rental.group_rental_user,1,1,1,0
access_equipment_rental_manager,equipment.rental.manager,model_equipment_rental,equipment_rental.group_rental_manager,1,1,1,1
```

### 3.1 Header row

- `id`: external ID for the access rule record.
- `name`: readable name.
- `model_id:id`: external ID of the model whose permissions are being defined.
- `group_id:id`: external ID of the group receiving these permissions.
- `perm_read`: permission to read records.
- `perm_write`: permission to update records.
- `perm_create`: permission to create records.
- `perm_unlink`: permission to delete records.

The `:id` suffix tells Odoo that the CSV value is an external ID reference, not a plain text value.

### 3.2 Rental User row

```csv
access_equipment_rental_user,equipment.rental.user,model_equipment_rental,equipment_rental.group_rental_user,1,1,1,0
```

This gives the Rental User group:

- read = `1` (allowed);
- write = `1` (allowed);
- create = `1` (allowed);
- unlink = `0` (not allowed).

So ordinary rental users can view, create, and edit rentals, but cannot delete them through normal ORM access checks.

### 3.3 Rental Administrator row

```csv
access_equipment_rental_manager,equipment.rental.manager,model_equipment_rental,equipment_rental.group_rental_manager,1,1,1,1
```

This gives the Rental Administrator group all four permissions, including delete.

Because the manager group implies the user group, managers also inherit the Rental User group membership. Odoo combines applicable ACL permissions; a permission granted by an applicable group can contribute to the user's effective access.

Important: ACLs are model-level permissions. The company record rule still filters which records are visible/accessible.

## 4. `report/equipment_rental_report.xml` — PDF report action and paper size

This file creates the paper format and report action. The actual page content is in `equipment_rental_templates.xml`.

### 4.1 Paper format record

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

- `report.paperformat` is an Odoo built-in model for PDF page settings.
- The record external ID is `paperformat_equipment_rental_agreement`.
- `name` is the label.
- `default` is false, so this is not declared as the global default paper format.
- `format` selects A4 paper.
- `orientation` selects Portrait.
- `margin_top`, `margin_bottom`, `margin_left`, and `margin_right` define page margins (in the units expected by Odoo's paper-format model, millimetres).
- `header_line` is false, so the report does not request a header separator line.
- `header_spacing` sets spacing for the header.
- `dpi` sets the rendering resolution used for PDF output.

`eval="False"` is Odoo XML data syntax to store the Boolean false value. It is not a Python statement in a normal `.py` file.

### 4.2 Report action record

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

- `ir.actions.report` is Odoo's built-in report-action model.
- `name` is the report label.
- `model` says the report prints `equipment.rental` records.
- `report_type="qweb-pdf"` tells Odoo to render a QWeb template and produce a PDF.
- `report_name` identifies the QWeb template using its module-qualified external ID.
- `report_file` is the report file/template technical name used by the report action.
- `binding_model_id` binds the report to the Equipment Rental model so it can appear in that model's Print menu.
- `binding_type="report"` identifies this binding as a report.
- `paperformat_id` selects the paper format created above.
- `print_report_name` is an expression used to generate the downloaded/printed file name. `object` refers to the record being printed; `%s` is replaced with `object.name`. The expression is evaluated by Odoo's report action machinery.

The report action is the connection between the Print menu and the QWeb template.

## 5. `report/equipment_rental_templates.xml` — QWeb PDF page

QWeb is Odoo's templating system. It uses XML elements plus special `t-*` attributes to loop, evaluate conditions, and display record values.

The PDF is not generated by a custom Python PDF library in this module. Odoo's report engine renders the QWeb template and converts it to PDF.

### 5.1 Template declaration

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <template id="report_equipment_rental_agreement">
```

- XML declaration and `<odoo>` root are standard for Odoo data.
- `<template>` creates a QWeb template.
- Its external ID is `equipment_rental.report_equipment_rental_agreement`, which matches the `report_name` in the report action.

### 5.2 Standard report container

```xml
<t t-call="web.html_container">
```

- `<t>` is a QWeb template instruction element.
- `t-call` calls another template.
- `web.html_container` is a standard Odoo report template that provides the HTML container and report rendering structure.

```xml
<t t-foreach="docs" t-as="rental">
```

- `t-foreach` loops over the records being printed.
- `docs` is the recordset supplied to the report template by Odoo's report engine.
- `t-as="rental"` gives each current record the variable name `rental`.
- If several rentals are printed together, the template generates a page for each one.

```xml
<t t-call="web.external_layout">
```

Calls Odoo's standard external report layout. It provides the common company header/footer layout used by Odoo reports.

```xml
<div class="page">
```

Creates the report page container. `page` is a standard Odoo report CSS class.

### 5.3 Report title

```xml
<h2 class="text-center">Equipment Rental Agreement</h2>
```

- `<h2>` is an HTML heading.
- `text-center` is a Bootstrap/Odoo CSS class that centers the title.
- The text is literal template content, not a Python variable.

### 5.4 Rental reference and status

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

- `row` and `col-6` are Bootstrap-style grid classes. Each column takes half the row width.
- `mt-4` and `mb-4` add top and bottom spacing.
- `<strong>` makes the label bold.
- `t-field="rental.name"` asks QWeb to display the `name` field from the current rental record.
- `t-field="rental.state"` displays the current status. Odoo's field rendering formats it using the field definition.

`t-field` is an Odoo QWeb directive. It is not Python syntax.

### 5.5 Customer details

```xml
<div class="row mb-4">
    <div class="col-6">
        <h4>Customer</h4>
        <div t-field="rental.customer_id"
             t-options='{"widget": "contact",
                         "fields": ["name", "address"],
                         "no_marker": true}'/>
```

- A row is created with two half-width columns.
- `<h4>` labels the section.
- `t-field="rental.customer_id"` renders the related customer.
- `t-options` configures the field renderer.
- `widget: contact` asks Odoo to use its built-in contact widget.
- `fields: ["name", "address"]` asks it to show the customer's name and address.
- `no_marker: true` disables the map/location marker decoration in that contact rendering.

The JSON-like value inside `t-options` is a QWeb/Odoo option value, not a separate Python dictionary in this source file.

### 5.6 Rental period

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

- The second column displays the rental schedule.
- `t-field` renders the start and end date using Odoo's date formatting.
- `<br/>` inserts a line break in the HTML report.
- `duration_days` is the computed field from the Python model.
- The final `<span>` contains the literal unit text `day(s)`.

### 5.7 Equipment and price table

```xml
<table class="table table-sm table-bordered">
```

Creates an HTML table. The CSS classes provide standard table styling, a compact size, and borders.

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

- `<thead>` contains the table header.
- `<tr>` is a table row.
- `<th>` is a header cell.
- `text-end` aligns numeric column headings to the right.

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

- `<tbody>` contains the data rows.
- `<td>` is a normal table cell.
- `rental.equipment_id` renders the selected product.
- `rental.quantity` renders the number of units.
- `rental.rental_price` renders the daily price using the monetary field's currency.
- `rental.duration_days` renders the number of days, followed by the literal unit.
- `rental.total_cost` renders the calculated total.

The values are read from the current Odoo record. The template does not calculate the price again; the Python computed field already contains the result.

### 5.8 Total summary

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

- Creates a row with a 7-column empty spacer and a 5-column total area.
- The table shows the label and the same computed total cost.
- `t-field` ensures the value is formatted according to Odoo's Monetary field/currency configuration.

### 5.9 Related quotation visibility condition

```xml
<div t-if="user.has_group('sales_team.group_sale_salesman') and rental.sale_order_id"
     class="mt-3">
    <strong>Related Quotation:</strong>
    <span t-field="rental.sale_order_id"/>
</div>
```

- `t-if` is a QWeb conditional. The block is rendered only when the expression is true.
- `user` is the current Odoo user object exposed to the report template.
- `user.has_group(...)` checks whether the user belongs to Odoo's built-in Salesperson group.
- `rental.sale_order_id` checks that a quotation is linked.
- `and` requires both conditions to be true.
- The quotation is rendered only for a Salesperson who has a linked quotation.
- `mt-3` adds top spacing.

This is report-display logic. It does not grant Sales access or replace the security rules.

### 5.10 Optional notes

```xml
<div t-if="rental.notes" class="mt-4">
    <h4>Notes and Terms</h4>
    <div t-field="rental.notes"/>
</div>
```

- The block appears only if the rental has notes.
- `t-field` outputs the Notes field.
- The heading is literal template text.

### 5.11 Signature area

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

- Creates a row with two signature areas and a spacer between them.
- The inline CSS `border-top: 1px solid #000;` draws a black horizontal line.
- The text labels the two signature lines.
- This is a visual signature area only. The source does not implement digital signing or store a signature image.

The remaining `</div>` and `</t>` tags close the page, external layout call, record loop, HTML container call, template, and Odoo root.

## 6. How the PDF report is connected to the Rental record

The complete relationship is:

```text
Print menu on equipment.rental
          |
          v
ir.actions.report record
          |
          | report_name
          v
QWeb template:
equipment_rental.report_equipment_rental_agreement
          |
          v
docs recordset supplied by Odoo
          |
          v
QWeb reads rental.name, rental.customer_id,
rental.duration_days, rental.total_cost, etc.
          |
          v
Odoo report engine renders HTML and creates PDF
```

The report is available because:
- the report action is bound to `equipment.rental`;
- the report action has `binding_type` set to `report`;
- its `report_name` matches the QWeb template external ID;
- the template uses fields defined on the Python model.

## 7. Installation and first-use walkthrough

The exact server setup depends on how Odoo is installed in your environment. The module itself can be installed using the standard Odoo add-on process.

### Step 1 — Put the module in an add-ons directory

Copy the `equipment_rental` folder (not just the ZIP) into a directory included in Odoo's `addons_path`.

For example, if your custom add-ons directory is `/opt/odoo/custom-addons`, the expected layout is:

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

The exact path is environment-specific. Do not copy this example path blindly if your Odoo configuration uses another add-ons directory.

### Step 2 — Restart Odoo and refresh the Apps list

Odoo must discover the new add-on. Restart the Odoo service/container if required by your deployment, then enable developer mode if you need technical menus and update the Apps list.

### Step 3 — Install the module

Open Apps, search for `Equipment Rental`, and install it. Odoo first installs the dependencies declared in the manifest (`base`, `product`, and `sale` if not already installed), then loads this module's Python and data files.

If installation fails, read the server log. XML external-ID errors often indicate that a referenced record was not loaded or a dependency is missing. Python traceback errors indicate an import, syntax, or model-definition problem.

### Step 4 — Give a user the Rental User group

Open the user's access rights/groups and assign the Equipment Rental / User group. The menu is restricted to that group. The Administrator group has the additional unlink permission in the CSV ACL.

The XML source explicitly adds the root and admin users to the Rental Administrator group, but other users may need to be assigned groups by an administrator.

### Step 5 — Prepare customer and equipment records

- Create or select a Contact for the customer.
- Create or select a product in Odoo Products to represent the equipment.
- Ensure the product/company configuration is compatible with the rental company.

This module uses existing Odoo Contacts and Products; it does not create those master records itself.

### Step 6 — Create a rental

Open Equipment Rental → Operations → Rentals, then create a record.

Enter:
- customer;
- equipment;
- optional Sales quotation;
- start date;
- end date;
- quantity;
- daily rental price;
- notes if needed.

The duration and total cost should be computed by Odoo.

### Step 7 — Confirm and return

- Save the record as Draft.
- Click Confirm.
- Once the equipment is returned, click Mark Returned.
- If you need to reopen a returned/cancelled rental for correction, click Reset to Draft.

The backend workflow rules still validate every transition.

### Step 8 — Print the agreement

Open a rental and use the Print menu to select Rental Agreement. Odoo should render the QWeb report using the configured A4 portrait paper format.

## 8. Practical test scenarios

These are manual checks based on the code's current behavior.

| Scenario | Expected result |
|---|---|
| Create a rental without a customer | Odoo rejects it because customer is required |
| Select an equipment product | The relation points to an existing product |
| End date equals start date | Duration is 1 day |
| End date is 2 days after start date | Duration is 3 days |
| Quantity is 0 | Validation error |
| Quantity is negative | Validation error |
| Daily price is negative | Validation error |
| Daily price is zero | Allowed |
| End date is before start date | Validation error |
| Link quotation for another customer | Validation error |
| Create a record with state `confirmed` directly | UserError; new rentals must start in draft |
| Draft → Confirmed | Allowed |
| Draft → Returned | Blocked |
| Confirmed → Returned | Allowed |
| Confirmed → Cancelled | Allowed |
| Returned → Draft | Allowed |
| Cancelled → Draft | Allowed |
| Rental User deletes a rental | Denied by the user's ACL |
| Rental Administrator deletes a rental | Allowed by this module's ACL, subject to other applicable rules |
| User opens Rentals menu without Rental User group | Menu is hidden |

## 9. Source-specific observations and boundaries

These are observations about the uploaded source, not additional features.

1. **No sequence is implemented.** `name` defaults to the translated text `New`. The form placeholder showing `RENT/2026/001` does not generate a reference.
2. **No stock reservation or availability check is implemented.** The module records equipment, quantity, and dates, but it does not check inventory levels or prevent overlapping rentals.
3. **No invoice/payment flow is implemented.** A rental total is calculated, but the source does not create an invoice or payment.
4. **No custom website/frontend is implemented.** The screens are standard Odoo backend views.
5. **No custom controller or JavaScript is included.** Browser/server interaction is handled by Odoo.
6. **The report has a visual signature line only.** There is no digital-signature workflow.
7. **The Sales link is optional.** A rental can exist without a Sales quotation.
8. **The quotation form field is restricted to Salespersons in the view.** The report also conditionally shows the related quotation only to a Salesperson when a quotation is linked.
9. **The record rule is company-based.** It filters rentals to companies in the user's allowed company context.
10. **The security XML uses `noupdate="1"`.** Existing databases may retain previously loaded group/rule values across a normal module upgrade.

## 10. Python versus Odoo versus XML/HTML

| Item in this project | Origin / role |
|---|---|
| `class`, `def`, `for`, `if`, `return`, `lambda`, `super()` | Python language |
| `dict`, `set`, `len`, `max`, `in`, comparisons, date subtraction | Python language / Python objects |
| `models.Model` | Odoo ORM |
| `fields.Char`, `fields.Many2one`, `fields.Date`, `fields.Monetary` | Odoo ORM field classes |
| `@api.depends`, `@api.constrains`, `@api.model_create_multi` | Odoo decorators |
| `self.env`, `self.env.ref`, `ensure_one`, `sudo`, `filtered` | Odoo ORM/environment APIs |
| `UserError`, `ValidationError` | Odoo exceptions |
| `ir.ui.view`, `ir.actions.act_window`, `res.groups`, `ir.rule` | Built-in Odoo technical models |
| `<form>`, `<list>`, `<field>`, `<button>`, `<menuitem>` | Odoo XML view/data vocabulary |
| `t-if`, `t-foreach`, `t-field`, `t-call` | Odoo QWeb directives |
| `<div>`, `<table>`, `<span>`, `<p>`, CSS classes | HTML/CSS used by Odoo views/reports |
| CSV access file | Data file interpreted by Odoo's security loader |
| Database insert/update and browser RPC | Odoo framework; not custom code in this module |

## 11. A senior-developer mental model

When reading an Odoo feature, ask these questions in order:

1. **What model owns the data?** Find `_name` or `_inherit` in Python.
2. **Which fields exist?** Read the field declarations.
3. **What business rules protect the data?** Find `create`, `write`, `@api.constrains`, and computed methods.
4. **Where does the user see it?** Find the XML list/form views.
5. **How does the user open it?** Find the window action and menu.
6. **Who can access it?** Read groups, ACL CSV, and record rules.
7. **What happens when a button is clicked?** Match the XML button's `name` to a Python method.
8. **How is output printed?** Match the report action's `report_name` to the QWeb template.
9. **How does the browser communicate with Python?** Odoo's built-in web client and RPC layer handle that unless the module explicitly adds custom frontend/controller code.

If you follow that order, the module becomes easier to understand because you move from data, to rules, to interface, to permissions, to output.

## 12. Final project summary

The `equipment_rental` add-on is a backend Odoo application module that introduces a rental model, links rentals to existing customers/products and optional Sales quotations, calculates rental duration and price, enforces a status workflow, restricts access by group and company, adds a smart button to Sales quotations, and prints a QWeb PDF agreement.

The important architectural lesson is that an Odoo feature is not just a Python file. It is a connected set of model definitions, data files, views, actions, menus, security rules, and reports. Odoo's framework loads these pieces and connects the browser interface to the backend ORM.
