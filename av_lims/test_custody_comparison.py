import unittest

import frappe
from frappe.model.base_document import BaseDocument

from av_lims.controllers import custody_event_unchanged, fields_unchanged, same_value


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

    def test_custody_business_fields(self):
        before = frappe._dict(
            event_time="2026-12-08 15:06:59",
            from_user="sender",
            to_user="receiver",
            location="Lab",
            acknowledged_by="receiver",
            acknowledged_on="2026-12-08 15:22:00",
            remarks="received",
        )
        after = frappe._dict(before)
        after.modified = "new timestamp"
        self.assertTrue(custody_event_unchanged(before, after))
        for field in before:
            changed = frappe._dict(after)
            changed[field] = "changed"
            self.assertFalse(custody_event_unchanged(before, changed), field)

    def test_locked_fields(self):
        before = frappe._dict(status="Raw Complete", observations=[{"code": "X", "value": 10}])
        after = frappe._dict(before)
        after.status = "Processed"
        self.assertTrue(fields_unchanged(after, before, ["observations"]))
        after.observations = [{"code": "X", "value": 11}]
        self.assertFalse(fields_unchanged(after, before, ["observations"]))

    def test_child_rows_cannot_be_added_removed_or_reordered(self):
        a = {"name": "a", "value": 1}
        b = {"name": "b", "value": 2}
        self.assertFalse(same_value([a, b], [a]))
        self.assertFalse(same_value([a], [a, b]))
        self.assertFalse(same_value([a, b], [b, a]))
