int: num_tests;
int: num_machines;
int: num_resources;

array[1..num_tests] of int: test_durations;

array[1..num_tests] of set of 1..num_machines: machines_per_test;
array[1..num_tests] of set of 0..num_resources: resources_per_test;

array[1..num_tests] of var int: start_time;
array[1..num_tests] of var int: end_time;
array[1..num_tests] of var int: machine_used;

solve minimize max(end_time);

output [
  "num_tests = ", show(num_tests), "\n",
  "num_machines = ", show(num_machines), "\n",
  "num_resources = ", show(num_resources), "\n\n",
  "test_durations = ", show(test_durations), "\n",
  "machines_per_test = ", show(machines_per_test), "\n",
  "resources_per_test = ", show(resources_per_test), "\n\n",
  "Start times: ", show(start_time), "\n",
  "End times: ", show(end_time), "\n\n",
  "Machines used by each test: ", show(machine_used), "\n"
];