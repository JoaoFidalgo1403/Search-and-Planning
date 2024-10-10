import sys
from minizinc import Instance, Model, Solver

NO_RESOURCES_MODEL = "./no_resources.mzn"
WITH_RESOURCES_MODEL = "./with_resources.mzn"
SOLVER_CONFIG = "chuffed"


### AUX FUNCTIONS ###

def string_to_int(set_of_elems):
    if set_of_elems != {''}:
        return set((int(elem[1:]) for elem in set_of_elems))
    return set()

def list_of_tests_per_machine(machine_num, start_time, machine_used, resources_per_test, test_ids):
    num_tests = len(machine_used)
    test_list = []

    for i in range(num_tests):
        if machine_used[i] == machine_num:
            test_name = f't{test_ids[i]+1}'
            test_start_time = start_time[i]
            test_resources = [f'r{resource}' for resource in resources_per_test[i]]
            test_list.append((test_name, test_start_time, test_resources))
    return test_list

def get_tests_with_resources(parsed_resources, resource_count):
    return [i for i, resources in enumerate(parsed_resources) if len(resources) == resource_count]

def get_durations_machines_resources(tests, parsed_durations, parsed_machines, parsed_resources):
    durations = [parsed_durations[i] for i in tests]
    machines = [parsed_machines[i] for i in tests]
    resources = [parsed_resources[i] for i in tests]
    return durations, machines, resources


def print_placed_tests_and_solution(placed_tests, solution):
    keys_placed_tests = ["start_time", "end_time", "machine_used", "resources", "test_ids"]
    keys_solution = ["start_time", "end_time", "machine_used"]

    print()
    print("[+] PLACED TESTS:", end="\t")
    for key in keys_placed_tests:
        print(f"{key}: {placed_tests[key]}", end="\t")
    print()

    print("[+] SOLUTION:", end="\t")
    for key in keys_solution:
        print(f"{key}: {solution[key]}", end="\t")
    print("\n")

### MAIN FUNCTIONS ###

def parser(file_path):
    gen_info = {}
    machines = []
    durations = []
    resources = []
    available_machines = []

    with open(file_path, 'r') as file:
        for line in file:
            line = line.strip()

            if line.startswith('%'):
                line_content = line.lstrip('%').strip() 
                if ':' in line_content:
                    key, value = map(str.strip, line_content.split(':', 1))
                    gen_info[key] = int(value)
                    if key == 'Number of machines':
                        available_machines = [f'm{i+1}' for i in range(int(value))]
                continue  

            if line.startswith('test'):
                clean_line = line.replace('test( ', '').rstrip(')')
                parts = clean_line.split(', ')
                
                t_duration = int(parts[1].strip())
                durations.append(t_duration)

                t_machines = set(parts[2].strip().strip('[]').replace("'", "").split(','))
                if t_machines == {''}:
                    t_machines = available_machines

                t_machines = string_to_int(t_machines)

                machines.append(t_machines)

                t_resources = set(parts[3].strip().strip('[]').replace("'", "").split(','))
                t_resources = string_to_int(t_resources)
    
                resources.append(t_resources)

    return gen_info, machines, durations, resources


def minizinc_solver(gen_info, durations, machines, placed_tests, resources=[], num_resources=0):
    model = WITH_RESOURCES_MODEL if num_resources else NO_RESOURCES_MODEL
    duration_sum = sum(durations)

    tsp = Model(model)
    config = Solver.lookup(SOLVER_CONFIG)
    instance = Instance(config, tsp)

    instance["num_tests"] = len(durations)
    instance["num_machines"] = gen_info["Number of machines"]

    if not placed_tests or not placed_tests.get("end_time"):
        instance["max_makespan"] = duration_sum
    else:
        instance["max_makespan"] = duration_sum + max(placed_tests["end_time"])

    instance["num_placed_tests"] = len(placed_tests["start_time"])

    instance["test_durations"] = durations
    instance["machines_per_test"] = machines

    instance["fixed_start_times"] = placed_tests["start_time"]
    instance["fixed_end_times"] = placed_tests["end_time"]
    instance["fixed_machine_used"] = placed_tests["machine_used"]

    if num_resources:                  # Only executes this if the model=WITH_RESOURCES_MODEL
        instance["fixed_resources_tests"] = placed_tests["resources"]
        instance["num_resources"] = gen_info["Number of resources"]
        instance["resources_per_test"] = resources

    # vvvv TO DELETE vvvv #
    print("Number of tests: ", len(durations))
    print("Number of machines: ", gen_info["Number of machines"])

    if num_resources:
        print("number of resources: ", num_resources)

    print("Durations: ", durations)
    print("Machines: ", machines)

    if num_resources:                  # Only executes this if the model=WITH_RESOURCES_MODEL 
        print("Resources: ", resources)
    # ^^^^^^^^^^^^^^^^^^^ #

    return instance.solve()


def write_output(output_file_name, result, num_machines, resources_per_test):
    makespan = max(result["end_time"])
    start_time = result["start_time"]
    machine_used = result["machine_used"]

    with open(output_file_name, 'w') as f:
        f.write(f"% Makespan : {makespan}\n")
        for m in range(1, num_machines + 1):
            tests_per_machine = list_of_tests_per_machine(m, start_time, machine_used, resources_per_test, result["test_ids"])
            #print("[ + ]    BEFORE SORT...\n")
            #print(tests_per_machine, "\n")
            tests_per_machine.sort(key=lambda x: x[1])
            #print("[ + ]    AFTER SORT...\n")
            #print(tests_per_machine, "\n")

            f.write(f"machine( 'm{m}', {len(tests_per_machine)}, {tests_per_machine})\n") 


def process_tests_by_resources(gen_info, parsed_machines, parsed_durations, parsed_resources):
    num_resources = gen_info['Number of resources']
    placed_tests = {}

    placed_tests["start_time"] = []
    placed_tests["end_time"] = []
    placed_tests["machine_used"] = []
    placed_tests["resources"] = []
    placed_tests["test_ids"] = []

    for r in range(num_resources, -1, -1):
        tests_for_r = get_tests_with_resources(parsed_resources, r)
        
        if not tests_for_r:
            continue
        
        durations, machines, resources = get_durations_machines_resources(tests_for_r, parsed_durations, parsed_machines, parsed_resources)
        
        if r != 0:
            solution = minizinc_solver(gen_info, durations, machines, placed_tests, resources, r)
        else:
            solution = minizinc_solver(gen_info, durations, machines, placed_tests)
        
        placed_tests["test_ids"].extend(tests_for_r)
        placed_tests["start_time"].extend(solution["start_time"])
        placed_tests["end_time"].extend(solution["end_time"])
        placed_tests["machine_used"].extend(solution["machine_used"])
        placed_tests["resources"].extend(resources)

        print(f"\033[32m[+] \033[0mSolved tests with \033[36m{r} resources\033[0m\n")
        #print_placed_tests_and_solution(placed_tests, solution)

    return placed_tests


### main() ####    

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 proj.py <input-file-name> <output-file-name>")
        sys.exit(1)

    input_file_name = sys.argv[1]
    output_file_name = sys.argv[2]

    gen_info, parsed_machines, parsed_durations, parsed_resources = parser(input_file_name)

    result = process_tests_by_resources(gen_info, parsed_machines, parsed_durations, parsed_resources)
    write_output(output_file_name, result, gen_info["Number of machines"], parsed_resources)
