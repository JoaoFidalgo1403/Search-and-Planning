# Search-and-Planning-Project

## Usage:
    python proj.py <input-file-name> <output-file-name>

## Known Issues:
    - Let's say that we have 5 tests:

        test( t1, 3,  [m1, m2, m3], [r1])
        test( t2, 7,  [m1, m2, m3], [r1])
        test( t3, 3, [m2], [])
        test( t4, 4, [m2], [])

#### Placement of tests

    |
 m1 |t1=|
 m2 |   |===t2==|
    |____________________

            ||
            VV

    |
 m1 |t1=|                   (3)
 m2 |t3=|===t2==|=t4=|      (3 + 7 + 4)
    |____________________   Makespan = 14

#### Correct placement of tests

    |
 m1 |===t2===|              (7)
 m2 |t3=|=t4=|t1=|          (3 + 4 + 3)
    |____________________   Makespan = 10

##### Solution:
    - Instead of separating the tests into sub-groups and once solved, those sub-groups are never touched again, what can be done is add a
    kind of priority queue: solve first the sub-groups with the highest number of resources (just as before), but now, what can be done is
    go back if needed, change those sub-groups and proceed onwards.

### To Try:
    - Find a way to instead of searching through every possibility and find the one with the shortest Makespan, propagate it like:

        . m1, t=0 -> "What test can be placed here?"
        . m2, t=0 -> "What test can be placed here?"
        ====//====
        . m1, t=duration(placed_test_1) -> "What test can be placed here?"
        . m2, t=duration(placed_test_2) -> "What test can be placed here?"

    This way, you may remove certain paths, improving performance.