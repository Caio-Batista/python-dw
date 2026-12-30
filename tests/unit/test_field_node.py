import ast
import unittest

from design.field_node import FieldNode


class TestFieldNode(unittest.TestCase):
    def test_call_name_from_syntax(self):
        for source, expected in [
            ("load()", "load"),
            ("client.fetch()", "fetch"),
            ("factory()()", "factory"),
        ]:
            with self.subTest(source=source):
                call = ast.parse(source, mode="eval").body
                field = FieldNode("placeholder", call, is_call=True)
                field.set_name_to_ast_name()
                self.assertEqual(field.get_name(), expected)

    def test_parent_name_uses_assignment_target(self):
        assignment = ast.parse("result = load()").body[0]
        call = assignment.value
        call.parent = assignment
        field = FieldNode("load", call, is_call=True)
        self.assertEqual(field.get_parent_name(), "result")
        self.assertEqual(field.get_name(), "load")

    def test_standalone_call_keeps_its_name(self):
        statement = ast.parse("load()").body[0]
        statement.value.parent = statement
        field = FieldNode("load", statement.value, is_call=True)
        self.assertEqual(field.get_parent_name(), "load")

    def test_nested_loops_only_include_direct_children(self):
        outer = ast.parse(
            "for row in rows:\n"
            "    count = 0\n"
            "    for item in row:\n"
            "        while pending(): pass\n"
            "    while ready(): pass\n"
        ).body[0]
        field = FieldNode("row", outer, is_loop=True)
        self.assertEqual(field.get_nested_loops(), [outer.body[1], outer.body[2]])
        self.assertEqual(FieldNode("count", outer.body[0]).get_nested_loops(), [])
