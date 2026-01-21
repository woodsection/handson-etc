"""Generate sample tasks for Flower monitoring demo"""

import time
import random
from tasks import quick_task, slow_task, random_task, failing_task, flaky_task


def main():
    print("Generating tasks for Flower monitoring...")
    print("Open http://localhost:5555 to see them!")
    print("Press Ctrl+C to stop.\n")
    
    task_count = 0
    
    try:
        while True:
            # Quick tasks
            for _ in range(random.randint(1, 5)):
                quick_task.delay(random.randint(1, 100))
                task_count += 1
            
            # Slow tasks
            if random.random() < 0.3:
                slow_task.delay(random.uniform(1, 3))
                task_count += 1
            
            # Random tasks
            for _ in range(random.randint(0, 3)):
                random_task.delay()
                task_count += 1
            
            # Occasional failures
            if random.random() < 0.1:
                failing_task.delay()
                task_count += 1
            
            # Flaky tasks
            if random.random() < 0.2:
                flaky_task.delay()
                task_count += 1
            
            print(f"Generated {task_count} tasks so far...", end="\r")
            time.sleep(0.5)
            
    except KeyboardInterrupt:
        print(f"\n\nTotal tasks generated: {task_count}")
        print("Check Flower UI for results!")


if __name__ == "__main__":
    main()
