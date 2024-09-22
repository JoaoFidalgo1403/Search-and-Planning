include "tests_data.dzn";

array[1..num_tests] of var 0..max_makespan: start_time;
array[1..num_tests] of var 0..max_makespan: end_time;
array[1..num_tests] of var 1..num_machines: machine_used;

% Machine Conflict Constraint
constraint
  forall(m in 1..num_machines) (
    forall(tA in 1..num_tests, tB in tA+1..num_tests) (
      machines_per_test[tA, m] = 1 /\ machines_per_test[tB, m] = 1
      /\ 
      (sum(i in 1..num_machines)(machines_per_test[tA,i])=1 
        \/ sum(i in 1..num_machines)(machines_per_test[tB,i])=1) -> 
      (end_time[tA] <= start_time[tB] \/ end_time[tB] <= start_time[tA])
    )
  );

% Ensure `machine_used` is consistent with `machines_per_test`
constraint
  forall(i in 1..num_tests) (
    machines_per_test[i, machine_used[i]] = 1
  );


% Resource Conflict Constraint
constraint
  forall(r in 1..num_resources) (
    forall(tA in 1..num_tests, tB in tA+1..num_tests) (
      resources_per_test[tA, r] = 1 /\ resources_per_test[tB, r] = 1
      /\ 
      (sum(i in 1..num_resources)(resources_per_test[tA,i])=1 
        \/ sum(i in 1..num_resources)(resources_per_test[tB,i])=1) -> 
      (end_time[tA] <= start_time[tB] \/ end_time[tB] <= start_time[tA])
    )
  );

% Linking start and end time
constraint
  forall(i in 1..num_tests) (
    end_time[i] = start_time[i] + test_durations[i]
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
  "End times: ", show(end_time), "\n\n",
  "Machines used by each test: ", show(machine_used), "\n"
];