include "tests_data.dzn";

int: num_tests;
int: num_machines;
int: num_resources;

array[1..num_tests] of int: test_durations;
array[1..num_tests] of set of 1..num_machines: machines_per_test;
array[1..num_tests] of set of 0..num_resources: resources_per_test;

array[1..num_tests] of var int: start_time;
array[1..num_tests] of var int: end_time;
array[1..num_tests] of var 1..num_machines: machine_used; % Ensure this is within valid range

% Non-negative start time constraint
constraint forall(i in 1..num_tests) (
  start_time[i] >= 0
);

% Link start_time and end_time
constraint forall(i in 1..num_tests) (
  end_time[i] = start_time[i] + test_durations[i]
);

% Constraint: Each test can only run on its specified machines
constraint
  forall(t in 1..num_tests) (
    machine_used[t] in machines_per_test[t]
  );

% Machine conflict constraint
constraint
  forall(m in 1..num_machines) (
    forall(tA in 1..num_tests) (
      forall(tB in 1..num_tests where tA != tB) (
        machine_used[tA] = m /\ machine_used[tB] = m ->
        (end_time[tA] <= start_time[tB] \/ end_time[tB] <= start_time[tA])
      )
    )
  );



% Define makespan as the maximum end time
var int: makespan = max([end_time[t] | t in 1..num_tests]);

% Objective: Minimize the makespan
solve minimize makespan;

% Output results
output [
  "Makespan: " ++ show(makespan) ++ "\n" ++
  concat([ show(start_time[t]) ++ " " ++ show(end_time[t]) ++ " " ++ show(machine_used[t]) ++ "\n" | t in 1..num_tests ])
];