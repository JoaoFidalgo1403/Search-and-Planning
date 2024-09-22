include "tests_data.dzn";

array[1..num_tests] of var int: starting_time_per_test;

%array[1..num_tests] of string: test_names;
%array[1..num_tests] of int: test_durations;
%array[1..num_tests, 1..num_machines] of int: machines_per_test;
%array[1..num_tests, 1..num_resources] of int: resources_per_test;

output [
  "num_tests = ", show(num_tests), "\n",
  "num_machines = ", show(num_machines), "\n",
  "num_resources = ", show(num_resources), "\n",
  "max_makespan = ", show(max_makespan), "\n\n",
  "test_names = ", show(test_names), "\n",
  "test_durations = ", show(test_durations), "\n",
  "machines_per_test = ", show(machines_per_test), "\n",
  "resources_per_test = ", show(resources_per_test), "\n",
];