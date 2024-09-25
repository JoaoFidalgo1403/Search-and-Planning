include "tests_data.dzn";

int: num_tests;
int: num_machines;
int: num_resources;

array[1..num_tests] of int: test_durations;
array[1..num_tests] of set of 1..num_machines: machines_per_test;
array[1..num_tests] of set of 0..num_resources: resources_per_test;

array[1..num_tests] of var int: start_time;
array[1..num_tests] of var int: end_time;
array[1..num_tests] of var int: machine_used;

% Link start_time and end_time
constraint forall(i in 1..num_tests) (
  end_time[i] = start_time[i] + test_durations[i]
);

% Machine conflict constraint
constraint
  forall(m in 1..num_machines) (
    forall(tA in 1..num_tests, tB in tA+1..num_tests) (
      machine_used[tA] = m /\ machine_used[tB] = m -> 
      (end_time[tA] <= start_time[tB] \/ end_time[tB] <= start_time[tA])
    )
);
  
% Resource conflict constraint
constraint
  forall(r in 1..num_resources) (
    forall(tA in 1..num_tests, tB in tA+1..num_tests) (
      resources_per_test[tA] = {r} /\ resources_per_test[tB] = {r} -> 
      (end_time[tA] <= start_time[tB] \/ end_time[tB] <= start_time[tA])
    )
  );

% Ensure machine_used is valid
constraint forall(i in 1..num_tests) (
  machine_used[i] in machines_per_test[i]
);

solve minimize max(end_time);