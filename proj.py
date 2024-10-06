import sys
from minizinc import Instance, Model, Solver

def parser(file_path):
    gen_info = {}
    machines = []
    durations = []
    resources = []
    tests = []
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

def string_to_int(set_of_elems):
    if set_of_elems != {''}:
        return set((int(elem[1:]) for elem in set_of_elems))
    return set()

############# TO DELETE #############

def write_dzn_file(dzn_file, gen_info, machines, durations, resources):
    
    with open(dzn_file, 'w') as file:
        # Write general information
        file.write(f"num_tests = {gen_info['Number of tests']};\n")
        file.write(f"num_machines = {gen_info['Number of machines']};\n")
        file.write(f"num_resources = {gen_info['Number of resources']};\n")

        file.write(f"test_durations = {durations};\n")
        file.write(f"machines_per_test = {machines};\n")
        file.write(f"resources_per_test = {resources}\n")

def write_output(output_file_name, result, num_machines, resources_per_test):
    makespan = result["makespan"]
    start_time = result["start_time"]
    machine_used = result["machine_used"]

    with open(output_file_name, 'w') as f:
        f.write(f"% Makespan : {makespan}\n")
        for m in range(1, num_machines + 1):
            tests_per_machine = list_of_tests_per_machine(m, start_time, machine_used, resources_per_test)
            f.write(f"machine( 'm{m}', {len(tests_per_machine)}, {tests_per_machine})\n")    # Probably missing that special char: " ’ "
            
def list_of_tests_per_machine(machine_num, start_time, machine_used, resources_per_test):
    num_tests = len(machine_used)
    test_list = []

    for i in range(num_tests):
        if machine_used[i] == machine_num:
            test_name = f't{i+1}'  # Test names are 't1', 't2', ...
            test_start_time = start_time[i]  # Start time of test i
            test_resources = list(resources_per_test[i])

            test_list.append((test_name, test_start_time, test_resources))

    return test_list
            
def minizinc_solver(gen_info, durations, machines, resources, solver_config):
    tsp = Model("./scheduleSolver.mzn")
    config = Solver.lookup(solver_config)
    instance = Instance(config, tsp)

    instance["num_tests"] = gen_info["Number of tests"]
    instance["num_machines"] = gen_info["Number of machines"]
    instance["num_resources"] = gen_info["Number of resources"]
    instance["max_makespan"] = sum(durations)

    instance["test_durations"] = durations
    instance["machines_per_test"] = machines
    instance["resources_per_test"] = resources


    print("Number of tests: ", gen_info["Number of tests"])
    print("Number of machines: ", gen_info["Number of machines"])
    print("number of resources: ", gen_info["Number of resources"])

    print("Durations: ", durations)
    print("Machines: ", machines)
    print("Resources: ", resources)

    return instance.solve() 

#####################################    

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 proj.py <input-file-name> <output-file-name>")
        sys.exit(1)

    input_file_name = sys.argv[1]
    output_file_name = sys.argv[2]
    dzn_file_name = "tests_data.dzn"

    gen_info, parsed_machines, parsed_durations, parsed_resources = parser(input_file_name)

    result = minizinc_solver(gen_info, parsed_durations, parsed_machines, parsed_resources, "gecode")

    write_output(output_file_name, result, gen_info["Number of machines"], parsed_resources)
    #write_dzn_file(dzn_file_name, gen_info, parsed_machines, parsed_durations, parsed_resources)



