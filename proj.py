import sys

def parser(file_path):
    gen_info = {}
    tests = []
    available_machines = []

    with open(file_path, 'r') as file:
        for line in file:
            line = line.strip()

            if line.startswith('%'):
                line_content = line.lstrip('%').strip() 
                if ':' in line_content:
                    key, value = map(str.strip, line_content.split(':', 1))
                    gen_info[key] = value
                    if key == 'Number of machines':
                        available_machines = [f'm{i+1}' for i in range(int(value))]
                continue  

            if line.startswith('test'):
                clean_line = line.replace('test(', '').rstrip(')')
                parts = clean_line.split(',')

                test_name = parts[0].strip().strip('’')
                duration = int(parts[1].strip())

                machines = parts[2].strip().strip('[]').replace("’", "").split(',')
                resources = parts[3].strip().strip('[]').replace("’", "").split(',')

                if machines == ['']:
                    machines = available_machines


                tests.append({
                    'test_name': test_name,
                    'duration': duration,
                    'machines': machines,
                    'resources': resources
                })

    return gen_info, tests


def write_output(output_file, gen_info, tests):
    with open(output_file, 'w') as file:
        file.write("gen_info:\n")
        for key, value in gen_info.items():
            file.write(f"{key}: {value}\n")

        file.write("\nParsed Tests:\n")
        for test in tests:
            file.write(f"{test}\n")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python proj.py <input-file-name> <output-file-name>")
        sys.exit(1)

    input_file_name = sys.argv[1]
    output_file_name = sys.argv[2]

    gen_info, parsed_tests = parser(input_file_name)
    write_output(output_file_name, gen_info, parsed_tests)
