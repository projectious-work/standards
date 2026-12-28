//! Reads tasks from JSON and validates them.

const std = @import("std");
const tasks = @import("tasks.zig");

/// A task without a title, or with a time that is not in UTC.
pub const InvalidTask = error{InvalidTask};

/// Parses the content of a task file. The caller releases the result with `deinit`.
pub fn parse(allocator: std.mem.Allocator, json: []const u8) !std.json.Parsed([]const tasks.Task) {
    const parsed = try std.json.parseFromSlice([]const tasks.Task, allocator, json, .{
        .allocate = .alloc_always,
    });
    errdefer parsed.deinit();
    for (parsed.value) |task| {
        if (task.title.len == 0 or !tasks.isTime(task.due)) return error.InvalidTask;
    }
    return parsed;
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
