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

% Resource conflict constraint
constraint forall(i in 1..num_tests-1, j in i+1..num_tests) (
    if resources_per_test[i] intersect resources_per_test[j] != {} then
        (end_time[i] <= start_time[j]) \/ (end_time[j] <= start_time[i])
    endif
);

% Machine conflict constraint
constraint forall(i in 1..num_tests-1, j in i+1..num_tests) (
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
