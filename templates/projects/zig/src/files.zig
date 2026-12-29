//! Reads tasks from JSON and validates them.

const std = @import("std");
const tasks = @import("tasks.zig");

/// A task without a title of one line, or with a time that is not in UTC.
pub const InvalidTask = error{InvalidTask};

/// A text. The type []const u8 alone would also accept a list of small numbers.
const Text = struct {
    value: []const u8,

    pub fn jsonParse(allocator: std.mem.Allocator, source: anytype, options: std.json.ParseOptions) !Text {
        if (try source.peekNextTokenType() != .string) return error.UnexpectedToken;
        return .{ .value = try std.json.innerParse([]const u8, allocator, source, options) };
    }
};

const Record = struct { title: Text, due: Text };

/// Parses the content of a task file. The caller releases the result with `deinit`.
pub fn parse(allocator: std.mem.Allocator, json: []const u8) !std.json.Parsed([]const tasks.Task) {
    const records = try std.json.parseFromSlice([]const Record, allocator, json, .{
        .allocate = .alloc_always,
    });
    errdefer records.deinit();
    const result = try records.arena.allocator().alloc(tasks.Task, records.value.len);
    for (records.value, result) |record, *task| {
        if (!isLine(record.title.value) or !tasks.isTime(record.due.value)) return error.InvalidTask;
        task.* = .{ .title = record.title.value, .due = record.due.value };
    }
    return .{ .arena = records.arena, .value = result };
}

fn isLine(text: []const u8) bool {
    for (text) |byte| if (std.ascii.isControl(byte)) return false;
    return text.len > 0;
}

test "reads a valid file" {
    const parsed = try parse(std.testing.allocator,
        \\[{"title": "Report", "due": "2020-01-01T09:00:00Z"}]
    );
    defer parsed.deinit();
    try std.testing.expectEqualStrings("Report", parsed.value[0].title);
}

test "refuses a time without zone, an empty title, and an unknown field" {
    try std.testing.expectError(error.InvalidTask, parse(std.testing.allocator,
        \\[{"title": "Report", "due": "2020-01-01T09:00:00"}]
    ));
    try std.testing.expectError(error.InvalidTask, parse(std.testing.allocator,
        \\[{"title": "", "due": "2020-01-01T09:00:00Z"}]
    ));
    try std.testing.expectError(error.UnknownField, parse(std.testing.allocator,
        \\[{"title": "a", "due": "2020-01-01T09:00:00Z", "x": 1}]
    ));
}
