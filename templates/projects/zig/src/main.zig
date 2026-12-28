//! The command line: wires the file to the rules and prints the result.

const std = @import("std");
const files = @import("files.zig");
const tasks = @import("tasks.zig");

const program = "starter-app";
const file_variable = "STARTER_APP_FILE";
const max_bytes = 10_000_000;

fn timeNow(io: std.Io, buffer: []u8) ![]const u8 {
    const seconds = std.Io.Clock.real.now(io).toSeconds();
    const clock: std.time.epoch.EpochSeconds = .{ .secs = @intCast(seconds) };
    const year = clock.getEpochDay().calculateYearDay();
    const month = year.calculateMonthDay();
    const day = clock.getDaySeconds();
    return std.fmt.bufPrint(buffer, "{d:0>4}-{d:0>2}-{d:0>2}T{d:0>2}:{d:0>2}:{d:0>2}Z", .{
        year.year,             month.month.numeric(),    month.day_index + 1,
        day.getHoursIntoDay(), day.getMinutesIntoHour(), day.getSecondsIntoMinute(),
    });
}

/// Prints the tasks that are due.
pub fn main(init: std.process.Init) !void {
    const arguments = try init.minimal.args.toSlice(init.arena.allocator());
    const path = if (arguments.len == 2) arguments[1] else init.environ_map.get(file_variable);
    if (arguments.len > 2 or path == null or path.?.len == 0) {
        std.log.err("usage: {s} <file>  (default: ${s})", .{ program, file_variable });
        std.process.exit(2);
    }
    const content = std.Io.Dir.cwd().readFileAlloc(init.io, path.?, init.gpa, .limited(max_bytes)) catch |err| {
        std.log.err("{s}: cannot be read ({t})", .{ path.?, err });
        std.process.exit(1);
    };
    defer init.gpa.free(content);
    const parsed = files.parse(init.gpa, content) catch |err| {
        std.log.err("{s}: not valid ({t})", .{ path.?, err });
        std.process.exit(1);
    };
    defer parsed.deinit();

    var time_buffer: [32]u8 = undefined;
    const due = try tasks.due(init.gpa, parsed.value, try timeNow(init.io, &time_buffer));
    defer init.gpa.free(due);

    var buffer: [1024]u8 = undefined;
    var writer: std.Io.File.Writer = .init(.stdout(), init.io, &buffer);
    for (due) |task| try writer.interface.print("{s}  {s}\n", .{ task.due, task.title });
    try writer.interface.flush();
}

test {
    std.testing.refAllDecls(@This());
}
