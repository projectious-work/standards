# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""One small file for each language, with the changes that touch a test or a check in it.

CASES: {language: (path, text, {change: (old text, new text)}, a new test)}."""

CASES = {
    'python': ('tests/test_a.py', (
            'import pytest\n'
            '\n'
            '@pytest.mark.parametrize("a,b", [\n'
            '    (1, 2),\n'
            '    (2, 4),\n'
            '])\n'
            'def test_two(a, b):\n'
            '    assert dbl(a) == b\n'
            '    assert dbl(b) > a\n'
            '\n'
            '\n'
            'class TestX:\n'
            '    def test_one(\n'
            '        self,\n'
            '    ) -> None:\n'
            '        assert dbl(1) == 2\n'
            '        with pytest.raises(ValueError):\n'
            '            dbl("x")\n'), {
        'remove': ((
                'def test_two(a, b):\n'
                '    assert dbl(a) == b\n'
                '    assert dbl(b) > a\n'), ''),
        'skip': ('    def test_one', '    @pytest.mark.skip\n    def test_one'),
        'fewer': ('    assert dbl(b) > a\n', ''),
        'value': ('== 2\n', '== 3\n'),
        'mute': ('dbl("x")', 'dbl("x")  # type: ignore'),
        'rename': ('test_two', 'test_double'),
    }, '\ndef test_new():\n    assert dbl(0) == 0\n'),
    'typescript': ('tests/a.test.ts', (
            'describe("d", () => {\n'
            '  it.each([\n'
            '    [1, 2],\n'
            '    [2, 4],\n'
            '  ])("two %i", (a, b) => {\n'
            '    expect(dbl(a)).toBe(b);\n'
            '  });\n'
            '  it("one", async () => {\n'
            '    expect(dbl(1)).toBe(2);\n'
            '    expect(dbl(3)).toBe(6);\n'
            '  });\n'
            '});\n'), {
        'remove': ((
                '  it("one", async () => {\n'
                '    expect(dbl(1)).toBe(2);\n'
                '    expect(dbl(3)).toBe(6);\n'
                '  });\n'), ''),
        'skip': ('it("one"', 'it.skip("one"'),
        'fewer': ('    expect(dbl(3)).toBe(6);\n', ''),
        'value': ('toBe(2)', 'toBe(3)'),
        'mute': ('    expect(dbl(1))', '    // @ts-ignore\n    expect(dbl(1))'),
        'rename': ('"one"', '"single"'),
        'case': ('    [2, 4],\n', ''),
    }, 'test("new", () => {\n  expect(1).toBe(dbl(1));\n});\n'),
    'go': ('a_test.go', (
            'package a\n'
            '\n'
            'func TestOne(t *testing.T) {\n'
            '\tfor _, c := range []struct{ a, b int }{\n'
            '\t\t{1, 2},\n'
            '\t\t{2, 4},\n'
            '\t} {\n'
            '\t\tif dbl(c.a) != c.b {\n'
            '\t\t\tt.Errorf("got %d", c.a)\n'
            '\t\t}\n'
            '\t}\n'
            '\tif dbl(0) != 0 {\n'
            '\t\tt.Fatal("zero")\n'
            '\t}\n'
            '}\n'), {
        'remove': ('func TestOne(', 'func helper('),
        'skip': ('\tfor _', '\tt.Skip("later")\n\tfor _'),
        'fewer': ('\t\tt.Fatal("zero")\n', ''),
        'value': ('{2, 4}', '{2, 5}'),
        'mute': ('dbl(0) != 0 {', 'dbl(0) != 0 { //nolint'),
        'rename': ('TestOne', 'TestDouble'),
        'case': ('\t\t{2, 4},\n', ''),
    }, '\nfunc TestNew(t *testing.T) {\n\tt.Log(1)\n}\n'),
    'rust': ('src/a.rs', (
            'fn dbl(a: i32) -> i32 {\n'
            '    a * 2\n'
            '}\n'
            '\n'
            '#[cfg(test)]\n'
            'mod tests {\n'
            '    #[test]\n'
            '    fn one() {\n'
            '        assert_eq!(dbl(1), 2);\n'
            '        assert!(dbl(2) > 3);\n'
            '    }\n'
            '\n'
            '    #[test]\n'
            '    #[should_panic]\n'
            '    fn two() {\n'
            '        dbl(i32::MAX);\n'
            '    }\n'
            '}\n'), {
        'remove': ((
                '    #[test]\n'
                '    fn one() {\n'
                '        assert_eq!(dbl(1), 2);\n'
                '        assert!(dbl(2) > 3);\n'
                '    }\n'), ''),
        'skip': ('#[test]\n    fn one', '#[test]\n    #[ignore]\n    fn one'),
        'fewer': ('        assert!(dbl(2) > 3);\n', ''),
        'value': ('dbl(1), 2', 'dbl(1), 3'),
        'mute': ('fn dbl', '#[allow(clippy::all)]\nfn dbl'),
        'rename': ('fn one', 'fn single'),
    }, '\n#[test]\nfn new() {\n    assert!(true);\n}\n'),
    'zig': ('src/a.zig', (
            'pub fn dbl(a: i32) i32 {\n'
            '    return a * 2;\n'
            '}\n'
            '\n'
            'test "one" {\n'
            '    try std.testing.expectEqual(2, dbl(1));\n'
            '    try std.testing.expect(dbl(2) > 3);\n'
            '}\n'
            '\n'
            'pub fn next() void {}\n'), {
        'remove': ((
                'test "one" {\n'
                '    try std.testing.expectEqual(2, dbl(1));\n'
                '    try std.testing.expect(dbl(2) > 3);\n'
                '}\n'), ''),
        'skip': ('test "one" {\n', 'test "one" {\n    if (true) return error.SkipZigTest;\n'),
        'fewer': ('    try std.testing.expect(dbl(2) > 3);\n', ''),
        'value': ('(2, dbl', '(3, dbl'),
        'mute': ('pub fn next() void {}', '// zig fmt: off\npub fn next() void {}'),
        'rename': ('"one"', '"single"'),
    }, '\ntest "new" {\n    try std.testing.expect(true);\n}\n'),
    'c': ('tests/test_a.c', (
            '#include <assert.h>\n'
            '\n'
            'static void test_one(void)\n'
            '{\n'
            '    assert(dbl(1) == 2);\n'
            '    assert(dbl(2) > 3);\n'
            '}\n'
            '\n'
            'int main(void)\n'
            '{\n'
            '    test_one();\n'
            '    return 0;\n'
            '}\n'), {
        'remove': ((
                'static void test_one(void)\n'
                '{\n'
                '    assert(dbl(1) == 2);\n'
                '    assert(dbl(2) > 3);\n'
                '}\n'), ''),
        'skip': ('    test_one();\n', ''),
        'fewer': ('    assert(dbl(2) > 3);\n', ''),
        'value': ('== 2', '== 3'),
        'mute': ('== 2);', '== 2); // NOLINT'),
        'rename': ('test_one', 'test_single'),
    }, '\nstatic void test_new(void)\n{\n    assert(1);\n}\n'),
    'cpp': ('tests/a_test.cpp', (
            '#include <gtest/gtest.h>\n'
            '\n'
            'TEST(Dbl, One) {\n'
            '  EXPECT_EQ(dbl(1), 2);\n'
            '  EXPECT_GT(dbl(2), 3);\n'
            '}\n'), {
        'remove': ((
                'TEST(Dbl, One) {\n'
                '  EXPECT_EQ(dbl(1), 2);\n'
                '  EXPECT_GT(dbl(2), 3);\n'
                '}\n'), ''),
        'skip': ('TEST(Dbl, One) {\n', 'TEST(Dbl, One) {\n  GTEST_SKIP();\n'),
        'fewer': ('  EXPECT_GT(dbl(2), 3);\n', ''),
        'value': ('(1), 2', '(1), 3'),
        'mute': ('(1), 2);', '(1), 2);  // NOLINT'),
        'rename': ('Dbl, One', 'Dbl, Single'),
    }, '\nTEST(Dbl, New) {\n  EXPECT_TRUE(true);\n}\n'),
    'shell': ('tests/a.bats', (
            '@test "one" {\n'
            '  run dbl 1\n'
            '  [ "$output" = 2 ]\n'
            '  [ "$status" -eq 0 ]\n'
            '}\n'), {
        'remove': ((
                '@test "one" {\n'
                '  run dbl 1\n'
                '  [ "$output" = 2 ]\n'
                '  [ "$status" -eq 0 ]\n'
                '}\n'), ''),
        'skip': ('  run', '  skip "later"\n  run'),
        'fewer': ('  [ "$status" -eq 0 ]\n', ''),
        'value': ('= 2', '= 3'),
        'mute': ('  run', '  # shellcheck disable=SC2086\n  run'),
        'rename': ('"one"', '"single"'),
    }, '\n@test "new" {\n  [ 1 -eq 1 ]\n}\n'),
    'sql': ('tests/a.sql', (
            'SELECT plan(2);\n'
            'SELECT is(dbl(1), 2);\n'
            'SELECT ok(dbl(2) > 3);\n'), {
        'skip': ('SELECT ok', 'SELECT skip(1);\nSELECT ok'),
        'fewer': ('SELECT ok(dbl(2) > 3);\n', ''),
        'value': ('(1), 2', '(1), 3'),
        'mute': ('(1), 2);', '(1), 2); -- noqa'),
    }, 'SELECT ok(true);\n'),
    'terraform': ('tests/a.tftest.hcl', (
            'run "one" {\n'
            '  command = plan\n'
            '  assert {\n'
            '    condition     = output.a == 2\n'
            '    error_message = "two"\n'
            '  }\n'
            '}\n'), {
        'remove': ((
                'run "one" {\n'
                '  command = plan\n'
                '  assert {\n'
                '    condition     = output.a == 2\n'
                '    error_message = "two"\n'
                '  }\n'
                '}\n'), ''),
        'fewer': ((
                '  assert {\n'
                '    condition     = output.a == 2\n'
                '    error_message = "two"\n'
                '  }\n'), ''),
        'value': ('== 2', '== 3'),
        'mute': ('  command', '  # tflint-ignore: x\n  command'),
        'rename': ('"one"', '"single"'),
    }, '\nrun "new" {\n  command = plan\n}\n'),
    'ansible': ('molecule/default/verify.yml', (
            '- hosts: all\n'
            '  tasks:\n'
            '    - name: One\n'
            '      ansible.builtin.assert:\n'
            '        that: a == 2\n'), {
        'remove': ((
                '    - name: One\n'
                '      ansible.builtin.assert:\n'
                '        that: a == 2\n'), ''),
        'skip': ('        that: a == 2\n', '        that: a == 2\n      ignore_errors: true\n'),
        'value': ('== 2', '== 3'),
        'mute': ('- name: One', '- name: One  # noqa: name'),
    }, '    - name: New\n      ansible.builtin.debug:\n'),
    'web': ('site/a.html', '<p>Hi</p>\n', {
        'mute': ('<p>', '<!-- [html-validate-disable-next x] -->\n<p>'),
    }, '<p>New</p>\n'),
    'dockerfile': ('Dockerfile', 'FROM a:1\nRUN x\n', {
        'mute': ('RUN x', '# hadolint ignore=DL3008\nRUN x'),
    }, 'RUN y\n'),
    'yaml': ('compose.yaml', 'a: 1\n', {
        'mute': ('a: 1', 'a: 1  # yamllint disable-line'),
    }, 'b: 2\n'),
    'markdown': ('README.md', '# A\n', {
        'mute': ('# A', '<!-- rumdl-disable MD001 -->\n# A'),
    }, '\nText\n'),
}
