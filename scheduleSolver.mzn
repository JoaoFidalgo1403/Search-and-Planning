int: num_tests;
int: num_machines;
int: num_resources;
int: max_makespan;

array[1..num_tests] of int: test_durations;
array[1..num_tests] of set of 1..num_machines: machines_per_test;
array[1..num_tests] of set of 0..num_resources: resources_per_test;

array[1..num_tests] of int: num_resources_per_test;

array[1..num_tests] of var 0..max_makespan: start_time;
array[1..num_tests] of var 0..max_makespan: end_time;
array[1..num_tests] of var 1..num_machines: machine_used;

var 0..max_makespan: makespan;

% Link start_time and end_time
constraint forall(i in 1..num_tests) (
  end_time[i] = start_time[i] + test_durations[i]
);

% CONSTRAINT NOT WORKING - CONSTRAINT IN PROGRESS ...
% Constraint to prioritize tests with the highest number of resources
constraint forall(n in 0..num_resources) (
    let {
        array[1..num_tests] of int: tests_with_n_resources = [i | i in 1..num_tests where num_resources_per_test[i] == n]
    } in
    if tests_with_n_resources != [] then
        forall(i in tests_with_n_resources) (
            start_time[i] >= 0
        )
    endif
);

% % % % % % % % % % % % % % % % % % % % % % % % % % % 
% % % % % % % % % % % % % % % % % % % % % % % % % % % 

% Resource conflict constraint
constraint forall(i in 1..num_tests, j in 1..num_tests where i != j) (
    if resources_per_test[i] intersect resources_per_test[j] != {} then
        (end_time[i] <= start_time[j]) \/ (end_time[j] <= start_time[i])
    endif
);

% Machine conflict constraint
constraint forall(i in 1..num_tests, j in 1..num_tests where i != j) (
    if machine_used[i] == machine_used[j] then
        (end_time[i] <= start_time[j]) \/ (end_time[j] <= start_time[i])
    endif
);

% Alternative constraint for machine assignment
constraint
  forall(t in 1..num_tests) (
    machine_used[t] in machines_per_test[t]
  );

% The makespan is the maximum of the end times
constraint makespan = max(end_time);

% Objective: Minimize the makespan
solve minimize makespan;