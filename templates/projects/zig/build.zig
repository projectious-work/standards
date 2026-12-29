//! Builds the program and its tests.

const std = @import("std");

/// Declares the steps `install`, `run`, and `test`.
pub fn build(b: *std.Build) void {
    const target = b.standardTargetOptions(.{});
    const optimize = b.standardOptimizeOption(.{ .preferred_optimize_mode = .ReleaseSafe });

    const module = b.createModule(.{
        .root_source_file = b.path("src/main.zig"),
        .target = target,
        .optimize = optimize,
    });
    const program = b.addExecutable(.{ .name = "starter-app", .root_module = module });
    b.installArtifact(program);

    const run = b.addRunArtifact(program);
    run.addPassthruArgs();
    b.step("run", "Run the program").dependOn(&run.step);

    const tests = b.addTest(.{ .root_module = module });
    b.step("test", "Run the tests").dependOn(&b.addRunArtifact(tests).step);
}
