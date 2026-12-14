import unittest

import frappe
from frappe.model.base_document import BaseDocument

from av_lims.controllers import same_value


class TestCustodyComparison(unittest.TestCase):
    def test_acknowledged_event_dictionary(self):
        before = frappe._dict(name="event", acknowledged_by="receiver", remarks="received")
        after = frappe._dict(before)
        after.modified = "new timestamp"
        self.assertTrue(same_value(before, after))
        after.remarks = "changed"
        self.assertFalse(same_value(before, after))

    def test_nested_child_documents(self):
        before = BaseDocument({"doctype": "Lab Custody Event", "remarks": "received"})
        after = BaseDocument({"doctype": "Lab Custody Event", "remarks": "received"})
        self.assertTrue(same_value([before], [after]))
        after.remarks = "changed"
        self.assertFalse(same_value([before], [after]))
