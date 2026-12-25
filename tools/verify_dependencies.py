"""Unmodified dependency tests, loaded by the main release checker."""
import ast
import ctypes as ct
import unittest
from unittest.mock import patch

import package_t1
from package_t1 import FILES
import run_local
import windows_job


def read(path):
    return package_t1.read_member(path).decode("utf-8")


def dependency_fixture():
    # The shared miniature project lives with the original test harness.
    from verify_t1 import dependency_fixture as factory
    return factory()


class DependencyChecks(unittest.TestCase):
    def test_c1_source_locations(self):
        for member in ("src/helper.m", "src/+rap/private/helper.m", "src/+data/helper.m",
                       "src/+rap/table.mat"):
            expected = f"C1: file location not allowed: {member}"
            with self.subTest(member=member), dependency_fixture() as f:
                f.write(member, "% invalid location\n")
                with self.assertRaises(ValueError) as caught:
                    package_t1.stage_versions()
                self.assertIn(expected, str(caught.exception).splitlines())
            with self.subTest(registered=member), dependency_fixture() as f:
                f.add_file(member, "% invalid location\n")
                f.refresh()
                for check in (package_t1.stage_versions, package_t1.build_bytes):
                    with self.assertRaises(ValueError) as caught:
                        check()
                    self.assertEqual(str(caught.exception), expected)

    def test_c1_root_member(self):
        with dependency_fixture() as f:
            f.add_file("helper.m", "function helper()\nend\n")
            f.refresh()
            with self.assertRaises(ValueError) as caught:
                package_t1.stage_versions()
            self.assertEqual(str(caught.exception), "C1: file location not allowed: helper.m")

    def test_c1_untracked_stage_helper(self):
        with dependency_fixture() as f:
            f.add_file("src/helper.m", "function helper()\nend\n")
            member = "src/+rap/ownS2.m"
            f.write(member, (f.root / member).read_text(encoding="utf-8") + "helper();\n")
            f.refresh()
            self.assertNotIn("src/helper.m", f.manifest["stages"]["S2"]["files"])
            with self.assertRaises(ValueError) as caught:
                package_t1.stage_versions()
            self.assertEqual(str(caught.exception), "C1: file location not allowed: src/helper.m")

    def test_c2_injected_concatenations(self):
        for expression, field in (("[boxes.fragile]", "fragile"),
                                  ("[order.boxes.valuable]", "valuable"),
                                  ("vertcat(b.uprightOnly)", "uprightOnly")):
            for member in ("src/+rap/ownS2.m", "START_HERE.m", "tests/sampleTest.m"):
                with self.subTest(expression=expression, member=member), dependency_fixture() as f:
                    if member not in f.files:
                        f.add_file(member, "function sampleTest()\nend\n")
                        f.refresh()
                        package_t1.stage_versions()
                    text = (f.root / member).read_text(encoding="utf-8")
                    f.write(member, text + "x = " + expression + ";\n")
                    f.refresh()
                    with self.assertRaises(ValueError) as caught:
                        package_t1.stage_versions()
                    self.assertEqual(str(caught.exception),
                        f"C2: {member}:{text.count(chr(10)) + 1}: direct concatenation of {field}")

    def test_c2_lexical_cases(self):
        positives = (("horzcat(b.fragile)", 1, "fragile"),
                     ("cat(1,b.fragile)", 1, "fragile"),
                     ("[boxes(idx).fragile]", 1, "fragile"),
                     ("[(b.valuable)]", 1, "valuable"),
                     ("x = [ ... ignored\n b.uprightOnly];", 2, "uprightOnly"),
                     ("x = b'; y = [b.valuable];", 1, "valuable"),
                     ("[b.fragile, y] = f();", 1, "fragile"),
                     ("[b.fragile(1)]", 1, "fragile"),
                     ("[b.fragile == true]", 1, "fragile"))
        for source, line, field in positives:
            with self.subTest(source=source):
                self.assertEqual(package_t1.flag_concatenations(source), [(line, field)])
                self.assertEqual(len(package_t1.mask_matlab(source)), len(source))
        negatives = ('["fragile" "valuable"]', "[b.fragileUnknown]", "{b.fragile}",
                     "[f(b.fragile) 1]", "% [b.fragile]\n", 'x = "[b.fragile]";',
                     "x = '[b.fragile]';", "x = 'a''[b.fragile]';",
                     "%{\n[b.fragile]\n%{\n[b.valuable]\n%}\n%}\n",
                     'x = "a""[b.fragile]";', "... [b.fragile]\n x = 1;")
        for source in negatives:
            with self.subTest(source=source):
                self.assertEqual(package_t1.flag_concatenations(source), [])
                self.assertEqual(len(package_t1.mask_matlab(source)), len(source))
        for member in FILES:
            if member.endswith(".m"):
                source = read(member)
                self.assertEqual(len(package_t1.mask_matlab(source)), len(source), member)

    def test_c3_document_characters(self):
        package_t1.stage_versions()
        real = package_t1.read_member
        for member in FILES:
            if not member.endswith(".md"):
                continue
            for char in ("\u4e2d", "\u3042", "\u30a2", "\u3002", "\uff0c"):
                def damaged(path):
                    return real(path) + (("\n" + char + "\n").encode("utf-8")
                                         if path == member else b"")
                with self.subTest(member=member, char=ascii(char)), patch.object(
                        package_t1, "read_member", damaged):
                    with self.assertRaises(ValueError) as caught:
                        package_t1.stage_versions()
                    self.assertEqual(str(caught.exception),
                        f"C3: {member}:{real(member).count(bytes([10])) + 2}: Chinese or Japanese character")

    def changes(self, fixture, before):
        after = fixture.labels()
        return {n for n in before if before[n] != after[n]}

    def test_chapter4_register_stage(self):
        with dependency_fixture() as f:
            before = f.labels()
            f.add_stage("S4")
            f.manifest["stages"]["S1"]["files"] = package_t1.computation_files()
            self.assertEqual(self.changes(f, before), {"S1"})
            self.assertEqual(set(f.labels()) - set(before), {"S4"})
            f.refresh()
            self.assertEqual(set(package_t1.stage_versions()), {"S1", "S2", "S3", "S4"})

    def test_chapter4_framework_only(self):
        for member in package_t1.FRAMEWORK_FILES:
            with self.subTest(member=member), dependency_fixture() as f:
                before = f.labels()
                f.change(member)
                self.assertEqual(self.changes(f, before), {"S1", "framework"})
                with self.assertRaises(ValueError) as caught:
                    package_t1.stage_versions()
                self.assertRegex(str(caught.exception), "S1.*computeVersion")
                self.assertRegex(str(caught.exception), "framework:.*version")
                f.refresh()
                package_t1.stage_versions()

    def test_chapter4_own_computation(self):
        with dependency_fixture() as f:
            before = f.labels()
            f.change("src/+rap/ownS2.m")
            self.assertEqual(self.changes(f, before), {"S1", "S2"})
            f.refresh()
            package_t1.stage_versions()

    def test_chapter4_shared_computation(self):
        with dependency_fixture() as f:
            before = f.labels()
            f.change("src/+rap/shared.m")
            self.assertEqual(self.changes(f, before), {"S1", "S2", "S3"})
            f.refresh()
            package_t1.stage_versions()

    def test_chapter4_omitted_dependency(self):
        with dependency_fixture() as f:
            f.manifest["stages"]["S2"]["files"].remove("src/+rap/shared.m")
            f.refresh()  # Even updated hashes cannot hide an incomplete closure.
            with self.assertRaisesRegex(ValueError, r"S2:.*src/\+rap/shared\.m"):
                package_t1.stage_versions()

    def test_chapter4_registry_extra_code(self):
        for mutation in (lambda text: text + "extra = 1;\n",
                         lambda text: text.replace("c.s1Jobs =", "extra = 1; c.s1Jobs ="),
                         lambda text: "%{\n" + text + "%}\n"):
            with dependency_fixture() as f:
                member = "src/+rap/stageRegistry.m"
                f.write(member, mutation((f.root / member).read_text(encoding="utf-8")))
                with self.assertRaisesRegex(ValueError, "stageRegistry.m"):
                    package_t1.stage_versions()

    def test_chapter4_revision(self):
        for name in ("S1", "S2"):
            with self.subTest(stage=name), dependency_fixture() as f:
                before = f.labels()
                f.manifest["stages"][name]["revision"] += 1
                self.assertEqual(self.changes(f, before), {name})
                f.refresh()
                package_t1.stage_versions()
        for value in (0, -1, True, 1.0, "1"):
            with self.subTest(value=value), dependency_fixture() as f:
                f.manifest["stages"]["S2"]["revision"] = value
                f.save()
                with self.assertRaisesRegex(ValueError, "S2: revision"):
                    package_t1.stage_versions()

    def test_chapter4_unlisted_fixture(self):
        with dependency_fixture() as f:
            f.write("tests/fixtures/unlisted.json", "{}\n")
            for check in (package_t1.stage_versions, package_t1.build_bytes):
                with self.assertRaisesRegex(ValueError, "tests/fixtures/unlisted.json"):
                    check()

    def test_chapter4_docs_and_python(self):
        for member in ("README.md", "tools/tool.py"):
            with self.subTest(member=member), dependency_fixture() as f:
                before = f.labels()
                f.change(member)
                self.assertEqual(self.changes(f, before), set())
                package_t1.stage_versions()

    def test_forbidden_and_unreachable_dependencies(self):
        for member in ("START_HERE.m", "src/+rap/codeVersion.m", "src/+rap/ownS3.m"):
            with self.subTest(member=member), dependency_fixture() as f:
                spec = f.manifest["stages"]["S2"]
                spec["files"] = sorted(spec["files"] + [member])
                f.refresh()
                with self.assertRaises(ValueError) as caught:
                    package_t1.stage_versions()
                self.assertIn("S2:", str(caught.exception))
                self.assertIn(member, str(caught.exception))

    def test_missing_case_and_dynamic_references(self):
        for text, expected in (("rap.missing();", "missing.m"),
                               ("rap.Shared();", "Shared.m"),
                               ("import rap.*", "dynamic"),
                               ("feval('x');", "dynamic"),
                               ("str2func('x');", "dynamic"),
                               ("eval('x');", "dynamic"),
                               ("evalc('x');", "dynamic"),
                               ("evalin('base','x');", "dynamic")):
            with self.subTest(text=text), dependency_fixture() as f:
                f.write("src/+rap/ownS2.m", "rap.shared();\n" + text + "\n")
                f.refresh()
                with self.assertRaises(ValueError) as caught:
                    package_t1.stage_versions()
                self.assertIn("S2:", str(caught.exception))
                self.assertIn(expected, str(caught.exception))

    def test_manifest_types_and_stage_contract(self):
        for action in (lambda m: m["stages"]["S2"].pop("files"),
                       lambda m: m["stages"]["S2"].update(files=True),
                       lambda m: m.update(framework=None),
                       lambda m: m.update(stages=[]),
                       lambda m: m["framework"].update(version=3),
                       lambda m: m["stages"].update(framework=m["stages"]["S2"])):
            with dependency_fixture() as f:
                action(f.manifest)
                f.save()
                with self.assertRaises(ValueError):
                    package_t1.stage_versions()
        for member, text, expected in (
                ("src/+rap/stageS2.m", 'stage.name = "wrong";\n', "S2:"),
                ("src/+rap/stageUnused.m", "% unregistered\n", "Unregistered stage"),
                ("src/+rap/codeVersion.m", "%{\nlabel = 1;\n%}\n", "codeVersion.m")):
            with dependency_fixture() as f:
                if member not in f.files:
                    f.add_file(member, text)
                else:
                    f.write(member, text)
                # Bind all content hashes without repairing the tested label or settings.
                f.manifest["stages"]["S1"]["files"] = package_t1.computation_files()
                versions = package_t1.computed_versions(f.manifest)
                f.manifest["framework"].update(versions["framework"])
                for name, values in versions["stages"].items():
                    f.manifest["stages"][name].update(values)
                f.save()
                with self.assertRaisesRegex(ValueError, expected):
                    package_t1.stage_versions()

    def test_windows_layout_and_manual_check_syntax(self):
        if ct.sizeof(ct.c_void_p) == 8:
            self.assertEqual(ct.sizeof(windows_job.JOBOBJECT_BASIC_LIMIT_INFORMATION), 64)
            self.assertEqual(ct.sizeof(windows_job.JOBOBJECT_EXTENDED_LIMIT_INFORMATION), 144)
        self.assertEqual(windows_job.JOBOBJECT_BASIC_LIMIT_INFORMATION.LimitFlags.offset, 16)
        ast.parse(read("tools/check_windows_job.py"), filename="tools/check_windows_job.py")
        self.assertEqual(set(run_local.JUDGES), set(package_t1.stage_versions()))
