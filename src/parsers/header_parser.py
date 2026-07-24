import re



class HeaderParser:


    def parse(self, text):


        result = {

            "tax_office": "",

            "section": ""

        }



        office = re.search(

            r"RTO\s+[A-Z ]+",

            text

        )


        if office:

            result["tax_office"] = office.group().strip()



        section = re.search(

            r"\d{3}[A-Z].+",

            text

        )


        if section:

            result["section"] = section.group().strip()



        return result