include "globals.mzn";
/*
 *  
 *  TO TRY:
 *    - add constraints to make resourced tests go first
 *    - for all tests that require no resources and no specified machine: start_time[i] <= start_time[i+1]
 *    - thinking about a way to correlate max-resource tests with the others and consequently reduce search space
 * 
 */

int: num_tests;
int: num_machines;
int: num_resources;
int: upper_bound;
int: lower_bound;

array[1..num_tests] of int: test_durations;
array[1..num_tests] of set of 1..num_machines: machines_per_test;
array[1..num_tests] of set of 1..num_resources: resources_per_test;

int: groups_n_resources;
array[1..groups_n_resources] of int: indices_n_resources;

array[1..num_tests] of var 0..upper_bound-min(test_durations): start_time;
array[1..num_tests] of var 1..num_machines: machine_used;
var lower_bound..upper_bound: makespan;

% Symmetry Breaking constraint #1
constraint increasing([start_time[i] | i in 1..indices_n_resources[1]]);

% Symmetry Breaking constraint #2
constraint forall(i in 2..groups_n_resources) (
    increasing([start_time[j] | j in indices_n_resources[i-1]..indices_n_resources[i]])
);

% Resource conflict constraint
constraint forall(i in 1..num_tests-1, j in i+1..num_tests) (
    if resources_per_test[i] intersect resources_per_test[j] != {} then
        (start_time[i] + test_durations[i] <= start_time[j]) \/ 
        (start_time[j] + test_durations[j] <= start_time[i])
    endif
);

% Machine conflict constraint
constraint forall(i in 1..num_tests-1, j in i+1..num_tests) (
    if machine_used[i] == machine_used[j] then
        (start_time[i] + test_durations[i] <= start_time[j]) \/ 
        (start_time[j] + test_durations[j] <= start_time[i])
    endif
);

% Alternative constraint for machine assignment
constraint forall(t in 1..num_tests) (machine_used[t] in machines_per_test[t]);

% The makespan is the maximum of the end times
constraint makespan = max([start_time[i] + test_durations[i] | i in 1..num_tests]);

% Objective: Minimize the makespan
solve satisfy;
