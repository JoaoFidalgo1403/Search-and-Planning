%include "globals.mzn"

int: num_tests;
int: num_placed_tests;
int: num_machines;
int: num_resources;
int: max_makespan;

array[1..num_tests] of int: test_durations;
array[1..num_tests] of set of 1..num_machines: machines_per_test;
array[1..num_tests] of set of 0..num_resources: resources_per_test;

array[1..num_placed_tests] of set of 0..num_resources: fixed_resources_tests;

array[1..num_placed_tests] of int: fixed_start_times;
array[1..num_placed_tests] of int: fixed_end_times;
array[1..num_placed_tests] of int: fixed_machine_used;

array[1..num_tests] of var 0..max_makespan: start_time;
array[1..num_tests] of var 0..max_makespan: end_time;
array[1..num_tests] of var 1..num_machines: machine_used;

% Link start_time and end_time
constraint forall(i in 1..num_tests) (
  end_time[i] = start_time[i] + test_durations[i]
);

% Placed tests machines conflict constraint
constraint
    forall(t in 1..num_tests) (
        forall(pt in 1..num_placed_tests) (
            machine_used[t] = fixed_machine_used[pt] ->
            (end_time[t] <= fixed_start_times[pt] \/ start_time[t] >= fixed_end_times[pt])
        )
    );

% Placed tests resources conflict constraint
constraint
  forall(r in 1..num_resources) (
    forall(t in 1..num_tests) (
      forall(pt in 1..num_placed_tests) (
        (r in resources_per_test[t] /\ r in fixed_resources_tests[pt]) ->
        (end_time[t] <= fixed_start_times[pt] \/ start_time[t] >= fixed_end_times[pt])
      )
    )
  );

%%%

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

/*
% Machine conflict constraint using disjunctive
constraint disjunctive(
    [start_time[t] | t in 1..num_tests],
    test_durations,
    [machine_used[t] | t in 1..num_tests]
);

% Cumulative constraint for managing resource usage
constraint forall(r in 1..num_resources) (
    cumulative(
        [start_time[t] | t in 1..num_tests where r in resources_per_test[t]],
        [test_durations[t] | t in 1..num_tests where r in resources_per_test[t]],
        [1 | t in 1..num_tests where r in resources_per_test[t]], % assuming each test uses 1 unit of resource
        1 % total capacity for the resource
    )
);

% Alternative constraint to handle machine assignment for each test
constraint forall(t in 1..num_tests) (
    let {
        array[1..num_machines] of var bool: machine_alternative = [machine_used[t] = m | m in 1..num_machines]
    } in
    alternative(start_time[t], test_durations[t], machine_alternative, machines_per_test[t])
);
*/

% Objective: Minimize the makespan
solve minimize max([end_time[t] | t in 1..num_tests]);