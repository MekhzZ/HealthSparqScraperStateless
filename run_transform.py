from tools.transform import transform_data

# Define your input directory and desired output filename
input_folder = "output/nevada"
output_file = "output/final_output.jsonl"

print("Starting transformation...")
transform_data(input_folder, output_file)
print(f"Done! Created {output_file}")