# Equipment Rental — Part 2: Screens, Menus, Actions, and Sales Integration

**Target:** Odoo 18.0  
**Audience:** Beginner Odoo developers  
**Source reviewed:** The uploaded `equipment_rental` module

Part 1 explained the Python models. This part explains how Odoo turns XML into screens, how the browser calls Python methods, and how the module adds a Rentals button to a Sales quotation.

## 1. XML in an Odoo module

XML is a markup/configuration language. In this project, XML files describe Odoo records such as views, actions, menus, security groups, and report definitions.

XML does not replace the Python model. It tells Odoo how to present and connect the model to the user.

A typical screen flow is:

```text
Menu click
   |
   v
Window action (ir.actions.act_window)
   |
   v
Odoo loads the model's list/form views
   |
   v
Odoo web client renders the screen in the browser
   |
   v
User clicks a button / saves a form
   |
   v
Odoo RPC request reaches the server
   |
   v
ORM calls the Python model method
```

The browser is the presentation layer. The Python model remains the backend source of business rules.

## 2. `views/equipment_rental_views.xml`

This file defines:
1. a list view;
2. a form view;
3. a window action that opens the model.

The outer structure is:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    ...
</odoo>
```

- The XML declaration says the document uses XML version 1.0 and UTF-8 text encoding.
- `<odoo>` is the root element used by Odoo data files.
- The child `<record>` elements create or update records in Odoo's database.

### 2.1 List view record

```xml
<record id="view_equipment_rental_list" model="ir.ui.view">
```

- `<record>` asks Odoo's data loader to create/update a database record.
- `id="view_equipment_rental_list"` is the external ID within this module. Other records or code can refer to it.
- `model="ir.ui.view"` means the record is an Odoo view definition. `ir.ui.view` is a built-in technical model.

```xml
<field name="name">equipment.rental.list</field>
<field name="model">equipment.rental</field>
```

- The first field is the technical/readable view name.
- The second says this view is for the `equipment.rental` model defined in Python.
- These are fields on Odoo's built-in `ir.ui.view` model, not fields on a rental record.

```xml
<field name="arch" type="xml">
```

`arch` means architecture: the XML structure that describes the view. `type="xml"` tells Odoo to interpret its content as XML.

### 2.2 The `<list>` element

```xml
<list string="Equipment Rentals"
      decoration-muted="state == 'cancelled'"
      decoration-success="state == 'returned'"
      decoration-info="state == 'confirmed'">
```

- `<list>` defines the list/table view in Odoo 18.
- `string` is the view title.
- `decoration-muted`, `decoration-success`, and `decoration-info` are Odoo view decoration expressions. They change the visual style of a row when the expression is true.
- `state` is the field defined in the Python model.
- The expression syntax is interpreted by Odoo's view system, not by the browser as arbitrary Python code.

The decorations make cancelled rows muted, returned rows successful/green-style, and confirmed rows informational/blue-style, according to the active Odoo theme.

### 2.3 Fields displayed in the list

```xml
<field name="name"/>
<field name="customer_id"/>
<field name="equipment_id"/>
```

Each `<field>` tells Odoo to show that model field as a column. The field names must exist on `equipment.rental`.

```xml
<field name="sale_order_id"
       optional="show"
       groups="sales_team.group_sale_salesman"/>
```

- Displays the linked Sales quotation.
- `optional="show"` makes the column optional but shown by default; users can generally manage optional columns in the list.
- `groups` limits the field's visibility to members of the built-in Salesperson group (`sales_team.group_sale_salesman`).
- The group is defined by Odoo's Sales module, not by this project.

```xml
<field name="start_date"/>
<field name="end_date"/>
<field name="quantity"/>
<field name="duration_days"/>
```

These show the rental dates, quantity, and computed duration.

```xml
<field name="currency_id" column_invisible="True"/>
```

- Includes the currency field in the view architecture but hides its column.
- The field can still be useful to Odoo's monetary widget so `total_cost` is formatted with the correct currency.
- `column_invisible` is an Odoo list-view attribute.

```xml
<field name="total_cost" sum="Total"/>
```

Displays the total cost column. `sum="Total"` asks Odoo to show a sum for this column in the list's aggregate/footer area where supported.

```xml
<field name="state"
       widget="badge"
       decoration-info="state == 'draft'"
       decoration-primary="state == 'confirmed'"
       decoration-success="state == 'returned'"
       decoration-danger="state == 'cancelled'"/>
```

- Displays the status field.
- `widget="badge"` asks Odoo to render it as a badge rather than plain text.
- The decoration expressions apply styles for each status.
- The possible values come from the Python Selection field.
- `decoration-*` names are Odoo view styling options.

The closing `</list>`, `</field>`, and `</record>` tags close the XML elements opened earlier. XML tags must be properly nested.

## 3. Form view record

```xml
<record id="view_equipment_rental_form" model="ir.ui.view">
    <field name="name">equipment.rental.form</field>
    <field name="model">equipment.rental</field>
    <field name="arch" type="xml">
```

This creates a second `ir.ui.view` record. Its model is again `equipment.rental`, but its architecture describes a form instead of a list.

### 3.1 Form root and header

```xml
<form string="Equipment Rental">
    <header>
```

- `<form>` defines a single-record editing/viewing screen.
- `string` is the form title.
- `<header>` is the area normally used for workflow buttons and status display.

### 3.2 Confirm button

```xml
<button name="action_confirm" type="object" string="Confirm"
        class="btn-primary" invisible="state != 'draft'"/>
```

- `<button>` creates a button in the form.
- `name="action_confirm"` is the Python method name on the current model.
- `type="object"` tells Odoo to call a method on the current recordset. This is how the XML button connects to `EquipmentRental.action_confirm()` in Python.
- `string="Confirm"` is the label displayed to the user.
- `class="btn-primary"` applies Odoo's primary-button styling.
- `invisible="state != 'draft'"` hides the button unless the record is in Draft.
- `state` is a field on the current rental.

The browser does not contain the Python method. When clicked, the Odoo web client sends a request to the server; the server calls the model method.

### 3.3 Mark Returned button

```xml
<button name="action_return" type="object" string="Mark Returned"
        class="btn-primary" invisible="state != 'confirmed'"/>
```

This calls `action_return()` on the rental. It is visible only when the current state is Confirmed.

### 3.4 Cancel button

```xml
<button name="action_cancel" type="object" string="Cancel"
        invisible="state in ('returned', 'cancelled')"/>
```

- Calls the Python method `action_cancel()`.
- It is hidden for Returned and Cancelled records.
- `state in (...)` is an Odoo view expression that checks whether the state is one of those values.

### 3.5 Reset button

```xml
<button name="action_reset_to_draft" type="object"
        string="Reset to Draft"
        invisible="state not in ('returned', 'cancelled')"/>
```

Calls `action_reset_to_draft()`. It is shown only for Returned or Cancelled records.

The `invisible` expressions improve the interface, but they are not the only workflow protection. A caller could attempt to invoke a method another way. The Python `write()` override enforces the actual allowed transitions.

### 3.6 Status bar

```xml
<field name="state" widget="statusbar"
       statusbar_visible="draft,confirmed,returned,cancelled"/>
```

- Shows the `state` field as a status bar.
- `widget="statusbar"` is an Odoo UI widget.
- `statusbar_visible` lists the statuses to display in the status bar.
- The values must match the stored keys in the Python Selection field.

### 3.7 Main sheet

```xml
<sheet>
```

`<sheet>` is an Odoo form layout container. It gives the form its standard sheet-like content area.

### 3.8 Rental title/reference area

```xml
<div class="oe_title">
    <label for="name"/>
    <h1>
        <field name="name" placeholder="e.g. RENT/2026/001"/>
    </h1>
</div>
```

- `<div>` is an HTML-style layout element supported in Odoo view architecture.
- `class="oe_title"` is an Odoo CSS class used for the main record title area.
- `<label for="name"/>` displays the label for the `name` field.
- `<h1>` is an HTML heading element used for prominent text.
- `<field name="name"/>` displays the model's `name` field.
- `placeholder` is hint text shown when the field is empty. It does not create a sequence or save that value automatically.

### 3.9 Two-column groups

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

- `<group>` is an Odoo form layout element.
- Nested groups create logical sections/columns.
- `string` supplies each section's title.
- The first group contains customer/equipment/quotation/price inputs.
- The second group contains dates and calculated totals.

### 3.10 Customer field

```xml
<field name="customer_id"
       options="{'no_create_edit': True}"/>
```

- Shows the `customer_id` Many2one field.
- `options` passes configuration to the relational-field widget.
- `no_create_edit: True` disables the quick create/edit option from this field's dropdown. It does not mean the user can never manage contacts elsewhere.

The actual relation points to `res.partner`, as defined in Python.

### 3.11 Equipment field

```xml
<field name="equipment_id"/>
```

Displays the `equipment_id` Many2one selector. It lets the user choose an existing `product.product` record.

### 3.12 Sales quotation field

```xml
<field name="sale_order_id"
       domain="[('partner_id', '=', customer_id),
                ('state', 'in', ['draft', 'sent'])]"
       context="{'default_partner_id': customer_id}"
       groups="sales_team.group_sale_salesman"/>
```

- Displays the optional Sales quotation relation.
- `domain` filters which Sales records are selectable:
  - `partner_id` must equal the selected rental `customer_id`;
  - `state` must be either `draft` or `sent`.
- `customer_id` is read from the current rental form.
- `context` passes a default value to the relational selector. `default_partner_id` asks the Sales form opened from this relation to default its customer to the current rental customer, where that creation flow supports it.
- `groups` restricts the field to the built-in Salesperson group.

The domain is a user-interface selection filter. The Python constraint `_check_quotation_customer()` is the backend validation that protects the customer relationship even when data is changed outside this widget.

### 3.13 Quantity and daily price

```xml
<field name="quantity"/>
<field name="rental_price"/>
```

These show the input fields defined in Python. The model constraints reject invalid quantity and negative price.

### 3.14 Dates and computed totals

```xml
<field name="start_date"/>
<field name="end_date"/>
<field name="duration_days" readonly="1"/>
<field name="currency_id" invisible="1"/>
<field name="total_cost" readonly="1"/>
```

- The first two fields let the user set the rental period.
- `duration_days` is read-only in the form because it is computed by Python.
- `currency_id` is hidden from the user but present in the view so monetary widgets can use it.
- `total_cost` is read-only because it is computed from duration, quantity, and price.

`readonly` and `invisible` are Odoo view attributes. The Python field definition and ORM still determine the actual model behavior.

### 3.15 Company field

```xml
<field name="company_id"
       groups="base.group_multi_company"/>
```

Shows the company field only to users in Odoo's built-in multi-company group. The model has a default active company and a currency related to that company.

### 3.16 Additional notes

```xml
<group string="Additional Information">
    <field name="notes"
           placeholder="Rental terms or internal notes..."/>
</group>
```

Creates a separate form section for optional notes. The placeholder is guidance only; the actual content is saved in the Python `notes` Text field.

The remaining closing tags close the sheet, form, architecture field, and record.

## 4. Window action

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

- `ir.actions.act_window` is an Odoo built-in model for actions that open model views.
- The external ID `action_equipment_rental` is referenced by the menu and by Python's `env.ref()`.
- `name` is the action title.
- `res_model` tells Odoo which model to open.
- `view_mode="list,form"` tells Odoo that users can open the list and form views.
- `help` defines empty-state help content.
- `type="html"` says the help body contains HTML markup.
- `<p>` is an HTML paragraph.
- `o_view_nocontent_smiling_face` is an Odoo CSS class used for the empty-state presentation.

## 5. `views/equipment_rental_menus.xml`

Menus are records in Odoo's menu system. They provide the navigation path that users click.

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
```

These are the XML declaration and Odoo root element.

### 5.1 Root menu

```xml
<menuitem id="menu_equipment_rental_root"
          name="Equipment Rental"
          sequence="30"
          groups="equipment_rental.group_rental_user"/>
```

- `<menuitem>` is Odoo's XML shortcut for creating a menu record.
- `id` is the external ID.
- `name` is the visible label.
- `sequence` controls ordering relative to other menus.
- `groups` makes this menu available to members of the custom Rental User group.

### 5.2 Operations submenu

```xml
<menuitem id="menu_equipment_rental_operations"
          name="Operations"
          parent="menu_equipment_rental_root"
          sequence="10"
          groups="equipment_rental.group_rental_user"/>
```

- Creates the Operations submenu.
- `parent` references the root menu by external ID.
- It is also restricted to the Rental User group.

### 5.3 Rentals menu item

```xml
<menuitem id="menu_equipment_rental"
          name="Rentals"
          parent="menu_equipment_rental_operations"
          action="action_equipment_rental"
          sequence="10"
          groups="equipment_rental.group_rental_user"/>
```

- Creates the clickable Rentals menu.
- It is placed under Operations.
- `action` references the window action defined in `equipment_rental_views.xml`.
- Clicking it opens the Equipment Rentals list/form action.
- The same group restriction applies.

The menu hierarchy is:

```text
Equipment Rental
└── Operations
    └── Rentals
```

## 6. `views/sale_order_views.xml` — modifying the Sales form

This file adds a smart button to Odoo's existing Sales quotation/order form.

### 6.1 Inherited view record

```xml
<record id="view_order_form_inherit_equipment_rental" model="ir.ui.view">
    <field name="name">sale.order.form.inherit.equipment.rental</field>
    <field name="model">sale.order</field>
    <field name="inherit_id" ref="sale.view_order_form"/>
```

- Creates an `ir.ui.view` record.
- The external ID identifies this inherited view.
- `name` is its technical/readable name.
- `model` says the target model is `sale.order`.
- `inherit_id` points to the existing Sales form view, whose external ID is `sale.view_order_form`.
- `sale.view_order_form` comes from Odoo's `sale` module. The dependency in the manifest ensures Sales is installed before this extension is loaded.

This is view inheritance: the module changes an existing screen without copying and replacing the whole original Sales form.

### 6.2 View architecture and XPath

```xml
<field name="arch" type="xml">
    <xpath expr="//div[@name='button_box']" position="inside">
```

- `arch` contains the view modification.
- `<xpath>` tells Odoo where to apply the change in the parent view.
- `expr="//div[@name='button_box']"` searches for a `div` whose `name` attribute is `button_box`.
- `position="inside"` inserts the new content inside that element.

The button box is the area where Odoo displays smart buttons on the Sales form.

### 6.3 Smart button

```xml
<button name="action_view_rentals"
        type="object"
        class="oe_stat_button"
        icon="fa-calendar"
        groups="equipment_rental.group_rental_user">
```

- `name="action_view_rentals"` identifies the Python method on `sale.order`.
- `type="object"` tells Odoo to call that method on the active Sales order.
- `oe_stat_button` is an Odoo CSS class for a smart/stat button.
- `icon="fa-calendar"` asks Odoo to show a calendar icon (using the icon set supported by the Odoo interface).
- `groups` restricts visibility to the custom Rental User group.

### 6.4 Count inside the smart button

```xml
<field name="rental_count"
       widget="statinfo"
       string="Rentals"/>
```

- Displays the `rental_count` field added to `sale.order` in Python.
- `widget="statinfo"` renders the value as the numeric information inside a smart button.
- `string="Rentals"` is its label.

When clicked, the button calls `SaleOrder.action_view_rentals()`. That method returns an action dictionary with a domain limiting the list to rentals linked to the current quotation. It also supplies defaults for a new rental.

The closing tags finish the button, XPath, architecture, and view record.

## 7. End-to-end Sales quotation flow

1. A Salesperson opens a quotation in the browser.
2. Odoo renders the inherited Sales form, including the Rentals smart button if the user belongs to the Rental User group.
3. `rental_count` is computed from `rental_ids` and displayed in the button.
4. The user clicks Rentals.
5. The browser requests the `action_view_rentals` object method from the Odoo server.
6. Python checks `ensure_one()`, reads the existing rental window action, and adds a domain for the current quotation.
7. Python also adds default context values for the quotation, customer, and company.
8. The method returns the action dictionary.
9. The Odoo web client opens the rental list filtered to this quotation.
10. If the user creates a rental from that action, the context can prefill the quotation/customer/company fields.

## 8. Important distinction: UI filters versus backend rules

This project uses both:

- XML `domain` to help users select only quotations for the current customer in the form.
- Python `@api.constrains` to reject a mismatched quotation/customer even if the record is changed through another route.

Similarly:

- XML `invisible` hides workflow buttons when they should not be used.
- Python's `write()` override enforces allowed state transitions.

A good Odoo design does not rely only on the browser to protect business data. UI conditions improve usability; backend validation protects the data.

## 9. What happens when a user clicks Save?

The XML form does not write SQL and does not directly connect to MySQL/PostgreSQL. Odoo's built-in web client serializes the form values and sends an RPC request to the Odoo server. The ORM then applies model logic and stores the data using Odoo's database layer.

This project contains no custom JavaScript to implement the save request, and no custom controller. Those capabilities are provided by Odoo itself.

## 10. Summary

- XML views describe which fields, buttons, labels, and sections appear.
- Window actions tell Odoo which model/view to open.
- Menus provide navigation to actions.
- `type="object"` buttons call Python model methods.
- View inheritance adds the smart button to the existing Sales form.
- Domains filter choices in the UI; Python constraints validate the underlying data.
- Odoo's web client handles browser/server communication; this add-on does not implement its own frontend transport.
