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

                #parts[0].strip().strip('’') # Test name
                
                t_duration = int(parts[1].strip())
                durations.append(t_duration)

                t_machines = set(parts[2].strip().strip('[]').replace("’", "").split(','))
                if t_machines == {''}:
                    t_machines = available_machines

                t_machines = string_to_int(t_machines)

                machines.append(t_machines)

                t_resources = set(parts[3].strip().strip('[]').replace("’", "").split(','))
                t_resources = string_to_int(t_resources)
    
                # Append the resources for the current test
                resources.append(t_resources if t_resources else set())

    return gen_info, machines, durations, resources

def string_to_int(set_of_elems):
    return set((0 if elem == '' else int(elem[1:]) for elem in set_of_elems if elem))

'''
######################
def write_dzn_file(dzn_file, gen_info, machines, durations, resources):
    
    with open(dzn_file, 'w') as file:
        # Write general information
        file.write(f"num_tests = {gen_info['Number of tests']};\n")
        file.write(f"num_machines = {gen_info['Number of machines']};\n")
        file.write(f"num_resources = {gen_info['Number of resources']};\n")

        file.write(f"test_durations = {durations};\n")
        file.write(f"machines_per_test = {machines};\n")
        file.write(f"resources_per_test = {resources}\n")


def list_of_machines(list_machines, num_of_machines):
    ret_list = []
    list_machines = [int(machine[1:]) for machine in list_machines]

    for i in range(0, num_of_machines):
        if i+1 not in list_machines:  # May be changed if the machines are listed in order!!
            ret_list.append(0)
        else:
            ret_list.append(1)
    
    return ret_list

def list_of_resources(list_resources, num_of_resources):
    ret_list = []

    if list_resources == ['']:
        list_resources = [0]
    else:
        list_resources = [int(resources[1:]) for resources in list_resources]

    for i in range(0, num_of_resources):
        if i+1 not in list_resources:  # May be changed if the resources are listed in order!!
            ret_list.append(0)
        else:
            ret_list.append(1)
    
    return ret_list
######################
'''

def write_output_txt(output_file, gen_info, machines, durations, resources):
    with open(output_file, 'w') as file:
        file.write("gen_info:\n")
        for key, value in gen_info.items():
            file.write(f"{key}: {value}\n")

        file.write("\nParsed Machines:\n")
        for machine in machines:
            file.write(f"{machine}\n")

        file.write("\nParsed Resources:\n")
        for resource in resources:
            file.write(f"{resource}\n")
        
        file.write("\nParsed Durations:\n")
        for duration in durations:
            file.write(f"{duration}\n")
            
    
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 proj.py <input-file-name> <output-file-name>")
        sys.exit(1)

    input_file_name = sys.argv[1]
    output_file_name = sys.argv[2]
    dzn_file_name = "tests_data.dzn"

    gen_info, parsed_machines, parsed_durations, parsed_resources = parser(input_file_name)

    write_output_txt(output_file_name, gen_info, parsed_machines, parsed_durations, parsed_resources)
    #write_dzn_file(dzn_file_name, gen_info, parsed_machines, parsed_durations, parsed_resources)

    #--- MINIZINC PYTHON SOLVER ---#

    tsp = Model("./scheduleSolver.mzn")
    chuffed = Solver.lookup("chuffed")
    instance = Instance(chuffed, tsp)

    instance["num_tests"] = gen_info["Number of tests"]
    instance["num_machines"] = gen_info["Number of machines"]
    instance["num_resources"] = gen_info["Number of resources"]

    instance["test_durations"] = parsed_durations
    instance["machines_per_test"] = parsed_machines
    #instance["resources_per_test"] = parsed_resources


    print("Number of tests: ", gen_info["Number of tests"])
    print("Number of machines: ", gen_info["Number of machines"])
    print("number of resources: ", gen_info["Number of resources"])

    print("Durations: ", parsed_durations)
    print("Machines: ", parsed_machines)
    print("Resources: ", parsed_resources)

    result = instance.solve()

    print("Starting times: ", result["start_time"])
    print("Ending times: ", result["end_time"])    
    print("Machine Used: ", result["machine_used"]) 

    ############## To add the output to a file!!! ##################
