import sys
from minizinc import Instance, Model, Solver

MINIZINC_MODEL = "./solver.mzn"
SOLVER_CONFIG = "highs"
#GOOD_SOLVERS = ['api', 'cbc', 'coin-bc', 'coinbc', 'float', 'highs', 'mip', 'org.minizinc.mip.coin-bc', 'osicbc']

### AUXILIAR FUNCTIONS ###

def string_to_int(set_of_elems):
    if set_of_elems != {''}:
        return set((int(elem[1:]) for elem in set_of_elems))
    return set()


def list_of_tests_per_machine(machine_num, start_time, machine_used, resources_per_test, tests_order):
    num_tests = len(machine_used)
    test_list = []

    for i in range(num_tests):
        if machine_used[i] == machine_num:
            test_name = f't{tests_order[i]}'                                        # 't1', 't2', ...
            test_start_time = start_time[i]                                         # Start time of test i
            test_resources = [f'r{resource}' for resource in resources_per_test[i]] # 'r1', 'r2', ...
            test_list.append((test_name, test_start_time, test_resources))
    return test_list


def estimate_makespan(machines, durations, resources, last_resources, n_mahcines):
    estimated_makespan = 0
    for i in range(1, len(resources)):
        if len(last_resources) > 1 and i > last_resources[len(last_resources)-2] and len(machines[i]) == n_mahcines:
            estimated_makespan += durations[i] / n_mahcines
        else:
            estimated_makespan += durations[i]

    return int(estimated_makespan)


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
    
                # Append the resources for the current test
                resources.append(t_resources)

    return gen_info, machines, durations, resources


def write_output(output_file_name, result, num_machines, resources_per_test, tests_order):
    makespan = result["makespan"]
    start_time = result["start_time"]
    machine_used = result["machine_used"]

    with open(output_file_name, 'w') as f:
        f.write(f"% Makespan : {makespan}\n")
        for m in range(1, num_machines + 1):
            tests_per_machine = list_of_tests_per_machine(m, start_time, machine_used, resources_per_test, tests_order)
            f.write(f"machine( 'm{m}', {len(tests_per_machine)}, {tests_per_machine})\n")

       
def minizinc_solver(gen_info, durations, machines, resources, indices_n_resources):
    tsp = Model(MINIZINC_MODEL)
    config = Solver.lookup(SOLVER_CONFIG)
    instance = Instance(config, tsp)

    max_makespan = sum(durations)
    estimated_makespan = estimate_makespan(machines, durations, resources, indices_n_resources, gen_info["Number of machines"])

    instance["num_tests"] = gen_info["Number of tests"]
    instance["num_machines"] = gen_info["Number of machines"]
    instance["num_resources"] = gen_info["Number of resources"]
    instance["max_makespan"] = max_makespan
    instance["groups_n_resources"] = len(indices_n_resources)
    instance["estimated_makespan"] = estimated_makespan

    instance["test_durations"] = durations
    instance["machines_per_test"] = machines
    instance["resources_per_test"] = resources
    instance["indices_n_resources"] = indices_n_resources

    instance["num_resources_per_test"] = [len(rs) for rs in resources]

    print("\033[33m[?] max_makespan = \033[0m", max_makespan)
    print("\033[33m[?] estimated_makespan = \033[0m", estimated_makespan)

    return instance.solve() 


def reorder_tests_by_resources_and_durations(machines, durations, resources, order):
    # Combine the test data into a list of tuples for sorting
    tests = list(zip(machines, durations, resources, order))
    
    # Sort first by number of resources (descending) then by machines (ascending) and then by duration (descending)
    tests.sort(key=lambda x: (len(x[2]), -len(x[0]), x[1]), reverse=True)
    
    # Unpack the sorted tests back into individual lists
    machines, durations, resources, order = zip(*tests)
    
    # Convert tuples back to lists
    machines = list(machines)
    durations = list(durations)
    resources = list(resources)
    order = list(order)

    return machines, durations, resources, order

def last_indices_n_resources_new(resources):
    last_indices = []
    num_resources = len(resources[0])

    for i in range(1, len(resources)):
        if len(resources[i]) <= num_resources/2:
            break
        elif len(resources[i]) != len(resources[i+1]):
            last_indices.append(i+1)

    return last_indices

def last_indices_n_resources_old(resources):
    last_indices = []

    for i in range(1, len(resources)):
        if len(resources[i]) == 0:
            break
        elif len(resources[i]) != len(resources[i+1]):
            last_indices.append(i+1)

    return last_indices

### main() ###

def main():
    if len(sys.argv) != 3:
        print("Usage: python3 proj.py <input-file-name> <output-file-name>")
        sys.exit(1)

    input_file_name = sys.argv[1]
    output_file_name = sys.argv[2]

    gen_info, parsed_machines, parsed_durations, parsed_resources = parser(input_file_name)
    tests_order = [i+1 for i in range(gen_info["Number of tests"])]

    parsed_machines, parsed_durations, parsed_resources, tests_order = reorder_tests_by_resources_and_durations(parsed_machines, parsed_durations, parsed_resources, tests_order)
    indices_n_resources = last_indices_n_resources_old(parsed_resources)

    print("Machines: ", parsed_machines)
    print("Durations: ", parsed_durations)
    print("Resources: ", parsed_resources)
    print("Last Indices: ", indices_n_resources)

    print("\n\033[32m[+] Initialized...\033[0m")
    result = minizinc_solver(gen_info, parsed_durations, parsed_machines, parsed_resources, indices_n_resources)
    print("\033[32m[+] Finished.\033[0m")
    write_output(output_file_name, result, gen_info["Number of machines"], parsed_resources, tests_order)


if __name__ == "__main__":
    main()
