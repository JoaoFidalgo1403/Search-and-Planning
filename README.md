# Search-and-Planning-Project

## Known issues:
    - Tests instead of starting as early as possible, they seem to start as late as 
    possible to keep the makespan at a minimum. This results in a correct solution 
    for simple cases, but is not ideal for more complex examples.
    
    - Doesn't show which machine is being used by which test. 
    (Compare input_file.txt with input_file_2.txt to understand the issue).
    
## Where the issues may reside:
    - They most likely reside in the constraint for the machines.

## Notes:
    - When a test doesn't need any resource (i.e. ['']), then it may be more beneficial
    if we say it as {} instead of {0} - one less iteration needed (or we may add an if)