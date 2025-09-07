"""
File:    network.py
Author:  Bliss Phinehas
Date:    May 05, 2025
Description:
  A program that simulates a phone network system with switchboards,
  trunk lines, and phone connections. Users can add switchboards and phones,
  connect switchboards, make and end calls, and save/load network configurations.
"""

import json


# Command constants
CMD_SWITCH_ADD = "switch-add"
CMD_SWITCH_CONNECT = "switch-connect"
CMD_PHONE_ADD = "phone-add"
CMD_START_CALL = "start-call"
CMD_END_CALL = "end-call"
CMD_DISPLAY = "display"
CMD_NETWORK_SAVE = "network-save"
CMD_NETWORK_LOAD = "network-load"
CMD_QUIT = "quit"
CMD_EXIT = "exit"

# Message constants
MSG_AREA_CODE_NOT_EXIST = "Area code {} does not exist."
MSG_NOT_CONNECTED = "{} and {} were not connected."
MSG_CONNECTED = "{} and {} are now connected."
MSG_UNABLE_DISCONNECT = "Unable to disconnect."
MSG_HANGING_UP = "Hanging up..."
MSG_CONNECTION_TERMINATED = "Connection Terminated."
MSG_NETWORK_SAVED = "Network saved to {}."
MSG_NETWORK_LOADED = "Network loaded from {}."
MSG_INVALID_COMMAND = "Invalid command."
MSG_ENTER_COMMAND = "Enter command: "

# Display format constants
FMT_SWITCHBOARD = "Switchboard with area code:  {}"
FMT_TRUNK_LINES = "    Trunk lines are:"
FMT_TRUNK_CONNECTION = "   \t  Trunk line connection to: {}"
FMT_LOCAL_PHONES = "    Local phone numbers are:"
FMT_PHONE_IN_USE = "   \t  Phone with number: {} is connected to {}"
FMT_PHONE_NOT_IN_USE = "   \t  Phone with number: {} is not in use."

# Error message constants
ERR_LOADING_NETWORK = "Error loading network: {}"


class Phone:
    """Class representing a phone in the network"""

    def __init__(self, number, area_code):
        """
        Initialize a new phone
        :param number: the phone number
        :param area_code: the area code of the phone
        :return: None
        """
        self.number = number
        self.area_code = area_code
        self.connected_to = None

    def is_in_use(self):
        """
        Check if the phone is currently in a call
        :param: None
        :return: True if phone is in a call, False otherwise
        """
        return self.connected_to is not None

    def connect_to(self, other_phone):
        """
        Connect this phone to another phone
        :param other_phone: the phone to connect to
        :return: None
        """
        self.connected_to = other_phone

    def disconnect(self):
        """
        Disconnect this phone from any call
        :param: None
        :return: None
        """
        self.connected_to = None

    def get_full_number(self):
        """
        Return the full phone number with area code
        :param: None
        :return: string representing full phone number with area code
        """
        return f"{self.area_code}-{self.number}"


class Switchboard:
    """Class representing a switchboard in the network"""

    def __init__(self, area_code):
        """
        Initialize a new switchboard
        :param area_code: the area code for this switchboard
        :return: None
        """
        self.area_code = area_code
        self.trunk_lines = []  # Connected switchboards
        self.phones = {}  # Local phones

    def add_phone(self, phone_number):
        """
        Add a phone to this switchboard
        :param phone_number: the number of the phone to add
        :return: None
        """
        self.phones[phone_number] = Phone(phone_number, self.area_code)

    def connect_switchboard(self, other_switchboard):
        """
        Connect this switchboard to another one
        :param other_switchboard: the switchboard to connect to
        :return: None
        """
        if other_switchboard.area_code not in self.trunk_lines:
            self.trunk_lines.append(other_switchboard.area_code)

    def has_phone(self, phone_number):
        """
        Check if this switchboard has a phone with the given number
        :param phone_number: the number to check
        :return: True if the phone exists, False otherwise
        """
        return phone_number in self.phones

    def get_phone(self, phone_number):
        """
        Get a phone by its number
        :param phone_number: the number of the phone to get
        :return: the Phone object with that number, or None
        """
        return self.phones.get(phone_number)


class Network:
    """Class representing the entire phone network"""

    def __init__(self):
        """
        Initialize a new network
        :param: None
        :return: None
        """
        self.switchboards = {}  # Dictionary of area_code -> Switchboard

    def add_switchboard(self, area_code):
        """
        Add a new switchboard with the given area code
        :param area_code: the area code for the new switchboard
        :return: None
        """
        if area_code not in self.switchboards:
            self.switchboards[area_code] = Switchboard(area_code)

    def connect_switchboards(self, area_code1, area_code2):
        """
        Connect two switchboards by their area codes
        :param area_code1: the first area code
        :param area_code2: the second area code
        :return: None
        """
        if area_code1 in self.switchboards and area_code2 in self.switchboards:
            self.switchboards[area_code1].connect_switchboard(
                self.switchboards[area_code2])
            self.switchboards[area_code2].connect_switchboard(
                self.switchboards[area_code1])

    def add_phone(self, full_number):
        """
        Add a phone to the network with the given full number
        :param full_number: the full phone number including area code
        :return: None
        """
        # Parse the full number to get area code and phone number
        parts = full_number.split('-', 1)
        area_code = parts[0]

        # Get the phone number without hyphens
        phone_number = ''.join(parts[1].split('-'))

        if area_code in self.switchboards:
            self.switchboards[area_code].add_phone(phone_number)
        else:
            print(MSG_AREA_CODE_NOT_EXIST.format(area_code))

    def find_path(self, start_area_code, end_area_code, visited=None):
        """
        Recursively find a path between two area codes
        :param start_area_code: the starting area code
        :param end_area_code: the destination area code
        :param visited: set of already visited area codes
        :return: True if a path exists, False otherwise
        """
        if visited is None:
            visited = set()

        # If we've already visited this area code, stop to avoid cycles
        if start_area_code in visited:
            return False

        # Mark this area code as visited
        visited.add(start_area_code)

        # If we've reached the destination, we've found a path
        if start_area_code == end_area_code:
            return True

        # Check if the start area code exists
        if start_area_code not in self.switchboards:
            return False

        # Try to find a path through each connected switchboard
        for next_area_code in self.switchboards[start_area_code].trunk_lines:
            if self.find_path(next_area_code, end_area_code, visited):
                return True

        # No path found
        return False

    def start_call(self, phone_number1, phone_number2):
        """
        Start a call between two phone numbers
        :param phone_number1: the first phone number
        :param phone_number2: the second phone number
        :return: None
        """
        # Parse the phone numbers
        parts1 = phone_number1.split('-', 1)
        area_code1 = parts1[0]
        number1 = ''.join(parts1[1].split('-'))

        parts2 = phone_number2.split('-', 1)
        area_code2 = parts2[0]
        number2 = ''.join(parts2[1].split('-'))

        # Check if the area codes and phone numbers exist
        if (area_code1 not in self.switchboards or
                area_code2 not in self.switchboards or
                not self.switchboards[area_code1].has_phone(number1) or
                not self.switchboards[area_code2].has_phone(number2)):
            print(MSG_NOT_CONNECTED.format(phone_number1, phone_number2))
            return

        # Get the phones
        phone1 = self.switchboards[area_code1].get_phone(number1)
        phone2 = self.switchboards[area_code2].get_phone(number2)

        # Check if either phone is already in use
        if phone1.is_in_use() or phone2.is_in_use():
            print(MSG_NOT_CONNECTED.format(phone_number1, phone_number2))
            return

        # Check if there's a path between the switchboards
        if area_code1 != area_code2 and not self.find_path(area_code1, area_code2):
            print(MSG_NOT_CONNECTED.format(phone_number1, phone_number2))
            return

        # Connect the phones
        phone1.connect_to(phone2.get_full_number())
        phone2.connect_to(phone1.get_full_number())
        print(MSG_CONNECTED.format(phone_number1, phone_number2))

    def end_call(self, phone_number):
        """
        End a call involving the given phone number
        :param phone_number: the phone number to disconnect
        :return: None
        """
        # Parse the phone number
        parts = phone_number.split('-', 1)
        area_code = parts[0]
        number = ''.join(parts[1].split('-'))

        # Check if the area code and phone number exist
        if (area_code not in self.switchboards or
                not self.switchboards[area_code].has_phone(number)):
            print(MSG_UNABLE_DISCONNECT)
            return

        # Get the phone
        phone = self.switchboards[area_code].get_phone(number)

        # Check if the phone is in use
        if not phone.is_in_use():
            print(MSG_UNABLE_DISCONNECT)
            return

        # Get the other phone in the call
        other_phone_number = phone.connected_to
        other_parts = other_phone_number.split('-', 1)
        other_area_code = other_parts[0]
        other_number = ''.join(other_parts[1].split('-'))

        if (other_area_code in self.switchboards and
                self.switchboards[other_area_code].has_phone(other_number)):
            other_phone = self.switchboards[other_area_code].get_phone(other_number)
            other_phone.disconnect()

        # Disconnect this phone
        phone.disconnect()
        print(MSG_HANGING_UP)
        print(MSG_CONNECTION_TERMINATED)

    def display(self):
        """
        Display the current state of the network
        :param: None
        :return: None
        """
        for area_code, switchboard in self.switchboards.items():
            print(FMT_SWITCHBOARD.format(area_code))

            print(FMT_TRUNK_LINES)
            for trunk_line in switchboard.trunk_lines:
                print(FMT_TRUNK_CONNECTION.format(trunk_line))

            print(FMT_LOCAL_PHONES)
            for number, phone in switchboard.phones.items():
                if phone.is_in_use():
                    print(FMT_PHONE_IN_USE.format(number, phone.connected_to))
                else:
                    print(FMT_PHONE_NOT_IN_USE.format(number))

    def save_network(self, filename):
        """
        Save the network configuration to a file
        :param filename: the file to save to
        :return: None
        """
        network_data = {
            "switchboards": {}
        }

        for area_code, switchboard in self.switchboards.items():
            network_data["switchboards"][area_code] = {
                "trunk_lines": switchboard.trunk_lines,
                "phones": list(switchboard.phones.keys())
            }

        # Use with statement for file handling
        with open(filename, 'w') as f:
            json.dump(network_data, f)

        print(MSG_NETWORK_SAVED.format(filename))

    def load_network(self, filename):
        """
        Load a network configuration from a file
        :param filename: the file to load from
        :return: None
        """
        try:
            # Use with statement for file handling
            with open(filename, 'r') as f:
                network_data = json.load(f)

            # Check if the necessary data exists
            if "switchboards" in network_data:
                # Clear the current network
                self.switchboards = {}

                # Add the switchboards
                for area_code, data in network_data["switchboards"].items():
                    self.add_switchboard(area_code)

                    # Add the phones if they exist
                    if "phones" in data:
                        for phone_number in data["phones"]:
                            self.switchboards[area_code].add_phone(phone_number)

                    # Connect the switchboards if trunk_lines exist
                    if "trunk_lines" in data:
                        for trunk_line in data["trunk_lines"]:
                            self.switchboards[area_code].trunk_lines.append(trunk_line)

                print(MSG_NETWORK_LOADED.format(filename))
            else:
                print(ERR_LOADING_NETWORK.format("Missing 'switchboards' data"))
        except FileNotFoundError:
            print(ERR_LOADING_NETWORK.format(f"File '{filename}' not found"))
        except json.JSONDecodeError:
            print(ERR_LOADING_NETWORK.format("Invalid JSON format"))
        except Exception as e:
            print(ERR_LOADING_NETWORK.format(str(e)))


def process_command(network, command):
    """
    Process a single command for the network
    :param network: the Network object to operate on
    :param command: the command string to process
    :return: the command name or empty string
    """
    parts = command.strip().split()

    if len(parts) > 0:
        if parts[0] == CMD_SWITCH_ADD and len(parts) == 2:
            network.add_switchboard(parts[1])

        elif parts[0] == CMD_SWITCH_CONNECT and len(parts) == 3:
            network.connect_switchboards(parts[1], parts[2])

        elif parts[0] == CMD_PHONE_ADD and len(parts) == 2:
            network.add_phone(parts[1])

        elif parts[0] == CMD_START_CALL and len(parts) == 3:
            network.start_call(parts[1], parts[2])

        elif parts[0] == CMD_END_CALL and len(parts) == 2:
            network.end_call(parts[1])

        elif parts[0] == CMD_DISPLAY and len(parts) == 1:
            network.display()

        elif parts[0] == CMD_NETWORK_SAVE and len(parts) == 2:
            network.save_network(parts[1])

        elif parts[0] == CMD_NETWORK_LOAD and len(parts) == 2:
            network.load_network(parts[1])

        elif parts[0] != CMD_QUIT and parts[0] != CMD_EXIT:
            print(MSG_INVALID_COMMAND)

    return parts[0] if parts else ""


def main():
    """
    Main function to run the RetrieverBell network simulation
    :param: None
    :return: None
    """
    network = Network()

    running = True
    while running:
        command = input(MSG_ENTER_COMMAND)
        result = process_command(network, command)

        if result == CMD_QUIT or result == CMD_EXIT:
            running = False


if __name__ == "__main__":
    main()