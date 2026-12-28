//! The rules. This file knows no files and no command line.

const std = @import("std");

/// Something to do until a point in time.
pub const Task = struct {
    /// What to do; never empty.
    title: []const u8,
    /// Point in time in UTC, such as `2026-01-05T09:00:00Z`.
    due: []const u8,
};

/// Tells whether a text is a point in time in UTC, such as `2026-01-05T09:00:00Z`.
pub fn isTime(text: []const u8) bool {
    const form = "dddd-dd-ddTdd:dd:ddZ";
    if (text.len != form.len) return false;
    for (text, form) |have, want| {
        if (if (want == 'd') !std.ascii.isDigit(have) else have != want) return false;
    }
    const month = number(text[5..7]);
    const day = number(text[8..10]);
    return month >= 1 and month <= 12 and day >= 1 and day <= daysIn(number(text[0..4]), month) and
        number(text[11..13]) < 24 and number(text[14..16]) < 60 and number(text[17..19]) < 60;
}

fn number(digits: []const u8) u16 {
    var value: u16 = 0;
    for (digits) |digit| value = value * 10 + (digit - '0');
    return value;
}

fn daysIn(year: u16, month: u16) u16 {
    const leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0);
    return switch (month) {
        2 => if (leap) 29 else 28,
        4, 6, 9, 11 => 30,
        else => 31,
    };
}

fn isEarlier(_: void, a: Task, b: Task) bool {
    // Points in time of this form have the same order as their texts.
    return std.mem.order(u8, a.due, b.due) == .lt;
}

/// Returns the tasks that are due at `now`, the oldest first. The caller owns the list; the
/// texts still belong to `all`.
pub fn due(allocator: std.mem.Allocator, all: []const Task, now: []const u8) ![]Task {
    var result: std.ArrayList(Task) = .empty;
    errdefer result.deinit(allocator);
    for (all) |task| {
        if (std.mem.order(u8, task.due, now) != .gt) try result.append(allocator, task);
    }
    std.mem.sort(Task, result.items, {}, isEarlier);
    return result.toOwnedSlice(allocator);
}

test "due tasks come oldest first" {
    const all = [_]Task{
        .{ .title = "now", .due = "2026-01-05T12:00:00Z" },
        .{ .title = "later", .due = "2026-01-05T12:00:01Z" },
        .{ .title = "old", .due = "2026-01-04T12:00:00Z" },
    };
    const result = try due(std.testing.allocator, &all, "2026-01-05T12:00:00Z");
    defer std.testing.allocator.free(result);
    try std.testing.expectEqual(2, result.len);
    try std.testing.expectEqualStrings("old", result[0].title);
    try std.testing.expectEqualStrings("now", result[1].title);
}

test "equal times keep their order" {
    const all = [_]Task{
        .{ .title = "one", .due = "2026-01-05T12:00:00Z" },
        .{ .title = "two", .due = "2026-01-05T12:00:00Z" },
    };
    const result = try due(std.testing.allocator, &all, "2026-01-05T12:00:00Z");
    defer std.testing.allocator.free(result);
    try std.testing.expectEqualStrings("one", result[0].title);
}

test "a time has a date that exists, and its zone" {
    try std.testing.expect(isTime("2026-01-05T12:00:00Z"));
    try std.testing.expect(isTime("2024-02-29T12:00:00Z"));
    try std.testing.expect(!isTime("2026-02-29T12:00:00Z"));
    try std.testing.expect(!isTime("2026-01-05T24:00:00Z"));
    try std.testing.expect(!isTime("2026-01-05T12:00:00"));
    try std.testing.expect(!isTime("2026-01-05 12:00:00Z"));
}
