/** Something to do until a point in time. */
export interface Task {
  readonly title: string;
  readonly due: Date;
}

/** Where the tasks come from. */
export interface TaskSource {
  /** Returns all tasks, in any order. */
  tasks(): Promise<readonly Task[]>;
}

/** Returns the tasks that are due at `now`, the oldest first. */
export async function dueTasks(source: TaskSource, now: Date): Promise<Task[]> {
  const tasks = await source.tasks();
  return tasks
    .filter((task) => task.due <= now)
    .toSorted((a, b) => a.due.getTime() - b.due.getTime());
}
