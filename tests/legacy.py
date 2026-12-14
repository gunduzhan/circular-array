"""Verify the frozen reference without executing v1 on a user's scene."""
import ast
import subprocess

code = subprocess.check_output(["git", "show", "v1.0:circular_array.py"]).decode()
tree = ast.parse(code)
defaults = {s.target.id: ast.literal_eval(arg.value)
            for cls in tree.body if isinstance(cls, ast.ClassDef)
            and cls.name == "CircularArrayProperties"
            for s in cls.body if isinstance(s, ast.AnnAssign)
            for arg in s.annotation.keywords if arg.arg == "default"}
assert (defaults["count"], defaults["radius"], defaults["distribution_mode"]) == (6, 2.0, "CIRCULAR")
assert 'props.rotation_offset' in code and 'Circular_Array_Center_' in code
print("v1.0 reference defaults verified")
