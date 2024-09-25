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
                resources.append(t_resources)

    return gen_info, machines, durations, resources

def string_to_int(set_of_elems):
    return set((0 if elem == '' else int(elem[1:])for elem in set_of_elems))


'''
def write_dzn_file(dzn_file, gen_info, tests):  # Always the same name, hence just need a var for it to be clean
    
    tests = dict_of_mzn_arrays(tests, gen_info)

    with open(dzn_file, 'w') as file:
        # Write general information
        file.write(f"int: num_tests = {gen_info['Number of tests']};\n")
        file.write(f"int: num_machines = {gen_info['Number of machines']};\n")
        file.write(f"int: num_resources = {gen_info['Number of resources']};\n")

        formatted_names = ', '.join([f'"{name}"' for name in tests['test_names']])
        file.write(f"array[1..num_tests] of string: test_names = [{formatted_names}];\n")
        file.write(f"array[1..num_tests] of int: test_durations = {tests['test_durations']};\n")

        file.write(f"array[1..num_tests, 1..num_machines] of int: machines_per_test = array2d(1..num_tests, 1..num_machines,\n")
        file.write(f"[\n")
        for index in tests['machines_per_test']:
            file.write(f"\t{', '.join(map(str, index))},\n")
        file.write(f"]);\n")

        file.write(f"array[1..num_tests, 1..num_resources] of int: resources_per_test = array2d(1..num_tests, 1..num_resources,\n")
        file.write(f"[\n")
        for index in tests['resources_per_test']:
            file.write(f"\t{', '.join(map(str, index))},\n")
        file.write(f"]);\n")
'''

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

'''
def dict_of_mzn_arrays(list_dict, gen_info):
    ret_dict = {}
    ret_dict['test_names'] = []
    ret_dict['test_durations'] = []
    ret_dict['machines_per_test'] = []
    ret_dict['resources_per_test'] = []

    for dicti in list_dict:
        for key in dicti:
            if key == 'test_name':
                ret_dict['test_names'].append(dicti[key])
            elif key == 'duration':
                ret_dict['test_durations'].append(dicti[key])
            if key == 'machines':
                ret_dict['machines_per_test'].append(list_of_machines(dicti[key], gen_info['Number of machines']))
            elif key == 'resources':
                ret_dict['resources_per_test'].append(list_of_resources(dicti[key], gen_info['Number of resources']))
    return ret_dict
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
        print("Usage: python proj.py <input-file-name> <output-file-name>")
        sys.exit(1)

    input_file_name = sys.argv[1]
    output_file_name = sys.argv[2]
    dzn_file_name = "tests_data.dzn"

    gen_info, parsed_machines, parsed_durations, parsed_resources = parser(input_file_name)

    write_output_txt(output_file_name, gen_info, parsed_machines, parsed_durations, parsed_resources)
    #write_dzn_file(dzn_file_name, gen_info, parsed_tests)

    #--- MINIZINC PYTHON SOLVER ---#

    tsp = Model("./scheduleSolver.mzn")
    chuffed = Solver.lookup("chuffed")
    instance = Instance(chuffed, tsp)

    instance["num_tests"] = gen_info["Number of tests"]
    instance["num_machines"] = gen_info["Number of machines"]
    instance["num_resources"] = gen_info["Number of resources"]

    instance["test_durations"] = parsed_durations
    instance["machines_per_test"] = parsed_machines     #2d array
    instance["resources_per_test"] = parsed_resources   #2d array

    result = instance.solve()

    ################################################################

    print("Number of tests: ", gen_info["Number of tests"])
    print("Number of machines: ", gen_info["Number of machines"])
    print("number of resources: ", gen_info["Number of resources"])

    print("Durations: ", parsed_durations)
    print("Machines: ", parsed_machines)
    print("Resources: ", parsed_resources)

    #print("Starting times: ", result["start_time"]) # TO DELETE
    #print("Ending times: ", result["end_time"])     # TO DELETE

    ############## To add the output to a file!!! ##################


    

