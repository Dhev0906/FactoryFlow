
from django.contrib.auth.decorators import login_required
from django.shortcuts import render


ROLE_DASHBOARDS = {
    "ADMIN": {
        "title": "Factory Administration",
        "description": "Manage orders, invoices, dispatch and payments.",
        "modules": [
            "Order Verification",
            "GST Billing",
            "Dispatch Management",
            "Payment Collection",
        ],
    },

    "SALESMAN": {
        "title": "Salesman Dashboard",
        "description": "Manage customers and submit sales orders.",
        "modules": [
            "Customer List",
            "Create New Order",
            "My Orders",
            "Customer-wise Sales",
        ],
    },

    "PRODUCTION": {
        "title": "Production Dashboard",
        "description": "Manage manufacturing and material consumption.",
        "modules": [
            "Raw Material Stock",
            "Bill of Materials",
            "Production Runs",
            "Wastage and Variance",
        ],
    },

    "AUDITOR": {
        "title": "Auditor Dashboard",
        "description": "View financial and manufacturing audit reports.",
        "modules": [
            "Sales Register",
            "GST Reports",
            "Stock Ledger",
            "Production Reports",
            "Outstanding Reports",
        ],
    },

    "OWNER": {
        "title": "Owner Dashboard",
        "description": "Monitor the overall business performance.",
        "modules": [
            "Business Overview",
            "Sales Analytics",
            "Production Analytics",
            "Cost per Packet",
            "Outstanding Dues",
        ],
    },
}


@login_required
def dashboard(request):

    role = request.user.role

    dashboard_data = ROLE_DASHBOARDS.get(
        role,
        {
            "title": "FactoryFlow Dashboard",
            "description": "Welcome to FactoryFlow.",
            "modules": [],
        }
    )

    context = {
        "dashboard_data": dashboard_data,
        "user_role": role,
    }

    return render(
        request,
        "accounts/dashboard.html",
        context
    )
