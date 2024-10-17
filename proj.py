import sys
from minizinc import Instance, Model, Solver
from datetime import timedelta

MINIZINC_MODEL = "./solver.mzn"
SOLVER_CONFIG = "highs"
BOUND_DIFF = 500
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
    start_time = result["start_time"]
    makespan = result["makespan"]
    machine_used = result["machine_used"]

    with open(output_file_name, 'w') as f:
        f.write(f"% Makespan : {makespan}\n")
        for m in range(1, num_machines + 1):
            tests_per_machine = list_of_tests_per_machine(m, start_time, machine_used, resources_per_test, tests_order)
            f.write(f"machine( 'm{m}', {len(tests_per_machine)}, {tests_per_machine})\n")

       
def minizinc_solver(gen_info, machines, durations, resources, indices_n_resources, upper_bound, lower_bound):
    tsp = Model(MINIZINC_MODEL)
    config = Solver.lookup(SOLVER_CONFIG)
    instance = Instance(config, tsp)

    instance["num_tests"] = gen_info["Number of tests"]
    instance["num_machines"] = gen_info["Number of machines"]
    instance["num_resources"] = gen_info["Number of resources"]
    instance["groups_n_resources"] = len(indices_n_resources)
    instance["upper_bound"] = upper_bound
    instance["lower_bound"] = lower_bound

    instance["test_durations"] = durations
    instance["machines_per_test"] = machines
    instance["resources_per_test"] = resources
    instance["indices_n_resources"] = indices_n_resources

    instance["num_resources_per_test"] = [len(rs) for rs in resources]

    print("\033[36m[?] upper_bound = \033[0m", upper_bound)
    print("\033[33m[?] lower_bound = \033[0m", lower_bound)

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



def estimate_makespan(machines, durations, resources, last_resources, n_machines):
    upper_bound = 0
    for i in range(1, len(resources)):

        if len(last_resources) > 1 and i > last_resources[len(last_resources)-2] and len(machines[i]) == n_machines:
            upper_bound += durations[i] / n_machines
        else:
            upper_bound += durations[i]
        
    return int(upper_bound)



def last_indices_n_resources_and_bounds(machines, durations, resources, n_machines):
    last_indices = []
    upper_bound = 0
    lower_bound = 0
    num_resources = len(resources[0])
    total_length_resources = len(resources)

    for i in range(0, total_length_resources):
        len_resources = len(resources[i])

        if i<total_length_resources-1:
            if len_resources != len(resources[i+1]):
                last_indices.append(i+1)

        if len_resources >= num_resources/2:
            lower_bound += durations[i]

        if len_resources <= 1 and len(machines[i]) == n_machines:
            upper_bound += durations[i]/ n_machines
        else:
            upper_bound += durations[i]

    return last_indices, int(upper_bound), lower_bound

def loop_minizinc_solver_old(gen_info, machines, durations, resources, indices_n_resources, max_bound, min_bound, output_file_name, order):
    mean = (max_bound-min_bound)/2

    mean_upper_bound = mean + BOUND_DIFF/2
    mean_lower_bound = mean - BOUND_DIFF/2
    
    upper_bound = mean_upper_bound
    lower_bound = mean_lower_bound

    JUMP_LENGTH = 2*BOUND_DIFF

    while(lower_bound>=min_bound):
        result = minizinc_solver(gen_info, machines, durations, resources, indices_n_resources, upper_bound, lower_bound)
        
        if result.solution is not None:
            write_output(output_file_name, result, gen_info["Number of machines"], resources, order)
        else:
            upper_bound += BOUND_DIFF
            lower_bound += BOUND_DIFF

        upper_bound -= JUMP_LENGTH
        lower_bound -= JUMP_LENGTH



def loop_minizinc_solver(gen_info, machines, durations, resources, indices_n_resources, max_bound, min_bound, output_file_name, order):
    mean = (max_bound-min_bound)//2

    mean_upper_bound = mean + BOUND_DIFF//2
    mean_lower_bound = mean - BOUND_DIFF//2
    
    upper_bound = mean_upper_bound
    lower_bound = mean_lower_bound

    jump_length = mean // 2

    while(jump_length>125):
        result = minizinc_solver(gen_info, machines, durations, resources, indices_n_resources, upper_bound, lower_bound)
        jump_length = jump_length // 2

        if result.solution is None:
            upper_bound += jump_length
            lower_bound += jump_length
        else:
            write_output(output_file_name, result, gen_info["Number of machines"], resources, order)
            upper_bound -= jump_length
            lower_bound -= jump_length

        print("\033[38m[?] jump_length = \033[0m", jump_length)
        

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
    indices_n_resources, max_bound, min_bound = last_indices_n_resources_and_bounds(parsed_machines, parsed_durations, parsed_resources, gen_info["Number of machines"])

    print("\033[31mMachines: \033[0m", parsed_machines)
    print("\033[31mDurations: \033[0m", parsed_durations)
    print("\033[31mResources: \033[0m", parsed_resources)
    print("\033[31mLast Indices: \033[0m", indices_n_resources)

    print("\n\033[32m[+] Started.\033[0m")

    print("\033[31m[?] max_makespan = \033[0m", sum(parsed_durations))
    print("\033[31m[?] max_bound = \033[0m", max_bound)
    print("\033[31m[?] min_bound = \033[0m", min_bound)

    #result = minizinc_solver(gen_info, parsed_machines, parsed_durations, parsed_resources, indices_n_resources, max_bound, min_bound)
    loop_minizinc_solver(gen_info, parsed_machines, parsed_durations, parsed_resources, indices_n_resources, max_bound, min_bound, output_file_name, tests_order)

    print("\033[32m[+] Finished.\033[0m")

if __name__ == "__main__":
    main()
