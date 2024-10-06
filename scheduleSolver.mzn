int: num_tests;
int: num_machines;
int: num_resources;
int: max_makespan;

array[1..num_tests] of int: test_durations;
array[1..num_tests] of set of 1..num_machines: machines_per_test;
array[1..num_tests] of set of 0..num_resources: resources_per_test;

array[1..num_tests] of var 0..max_makespan: start_time;
array[1..num_tests] of var 0..max_makespan: end_time;
array[1..num_tests] of var 1..num_machines: machine_used;

var 0..max_makespan: makespan;

% Non-negative start time constraint
constraint forall(i in 1..num_tests) (
  start_time[i] >= 0
);

% Link start_time and end_time
constraint forall(i in 1..num_tests) (
  end_time[i] = start_time[i] + test_durations[i]
);

% Machine conflict constraint
constraint
  forall(tA in 1..num_tests) (
    forall(tB in tA+1..num_tests) (
      machine_used[tA] = machine_used[tB] ->
      (end_time[tA] <= start_time[tB] \/ end_time[tB] <= start_time[tA])
    )
  );
 
% Resource conflict constraint
constraint
  forall(r in 1..num_resources) (
    forall(tA in 1..num_tests) (
      forall(tB in tA+1..num_tests) (
        (r in resources_per_test[tA] /\ r in resources_per_test[tB]) ->
        (end_time[tA] <= start_time[tB] \/ end_time[tB] <= start_time[tA])
      )
    )
  );
  
% Constraint: Each test can only run on its specified machines
constraint
  forall(t in 1..num_tests) (
    machine_used[t] in machines_per_test[t]
  );

% Define makespan as the maximum end time
constraint makespan = max([end_time[t] | t in 1..num_tests]);

% Objective: Minimize the makespan
solve minimize makespan;