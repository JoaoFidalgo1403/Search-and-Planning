include "tests_data.dzn";

array[1..num_tests] of var 0..max_makespan: start_time;
array[1..num_tests] of var 0..max_makespan: end_time;

% Linking start and end time
constraint
  forall(i in 1..num_tests) (
    end_time[i] = start_time[i] + test_durations[i]
  );

% Machine Conflict Constraint
constraint
  forall(m in 1..num_machines) (
    forall(tA in 1..num_tests, tB in tA+1..num_tests) (
      machines_per_test[tA, m] = 1 /\ machines_per_test[tB, m] = 1 -> 
      (end_time[tA] <= start_time[tB] \/ end_time[tB] <= start_time[tA])
    )
  );

% Resource Conflict Constraint
constraint
  forall(r in 1..num_resources) (
    forall(tA in 1..num_tests, tB in tA+1..num_tests) (
      resources_per_test[tA, r] = 1 /\ resources_per_test[tB, r] = 1 -> 
      (end_time[tA] <= start_time[tB] \/ end_time[tB] <= start_time[tA])
    )
  );

% Makespan Constraint
constraint
  max(end_time) <= max_makespan;

solve minimize max(end_time);

output [
  "num_tests = ", show(num_tests), "\n",
  "num_machines = ", show(num_machines), "\n",
  "num_resources = ", show(num_resources), "\n",
  "max_makespan = ", show(max_makespan), "\n\n",
  "test_names = ", show(test_names), "\n",
  "test_durations = ", show(test_durations), "\n",
  "machines_per_test = ", show(machines_per_test), "\n",
  "resources_per_test = ", show(resources_per_test), "\n\n",
  "Start times: ", show(start_time), "\n",
  "End times: ", show(end_time)
];