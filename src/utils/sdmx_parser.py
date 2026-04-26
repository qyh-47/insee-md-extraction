"""
SDMX Parser Utility

Parses SDMX (Statistical Data and Metadata eXchange) responses.
"""

import logging
from typing import Any, Dict, List, Optional
import xml.etree.ElementTree as ET

logger = logging.getLogger(__name__)

# SDMX namespace
SDMX_NS = {
    'message': 'http://www.sdmx.org/resources/sdmxml/schemas/v2_1/message',
    'structure': 'http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure',
    'common': 'http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common'
}


class SDMXParser:
    """
    Parser for SDMX XML responses from INSEE BDM API.
    """
    
    def __init__(self):
        self.namespaces = SDMX_NS
    
    def parse_dataflow_response(self, xml_content: str) -> List[Dict[str, Any]]:
        """
        Parse dataflow list from SDMX response.
        
        Args:
            xml_content: Raw XML string
            
        Returns:
            List of dataflow dictionaries
        """
        dataflows = []
        
        try:
            root = ET.fromstring(xml_content)
            
            # Find all Dataflow elements
            for df in root.findall('.//structure:Dataflow', self.namespaces):
                dataflow = {
                    'id': df.get('id', ''),
                    'agencyID': df.get('agencyID', ''),
                    'version': df.get('version', ''),
                    'urn': df.get('urn', ''),
                    'name_fr': '',
                    'name_en': '',
                    'series_count': 0,
                    'url': ''
                }
                
                # Get names
                for name in df.findall('common:Name', self.namespaces):
                    lang = name.get('{http://www.w3.org/XML/1998/namespace}lang', 'fr')
                    if lang == 'fr':
                        dataflow['name_fr'] = name.text or ''
                    elif lang == 'en':
                        dataflow['name_en'] = name.text or ''
                
                # Get annotations
                for ann in df.findall('common:Annotations/common:Annotation', self.namespaces):
                    ann_type = ann.find('common:AnnotationType', self.namespaces)
                    ann_text = ann.find('common:AnnotationText', self.namespaces)
                    
                    if ann_type is not None and ann_text is not None:
                        if ann_type.text == 'Nombre de séries :
                            dataflow['series_count'] = int(ann_text.text or '0')
                
                # Get URL annotation
                for ann in df.findall('common:Annotations/common:Annotation', self.namespaces):
                    ann_url = ann.find('common:AnnotationURL', self.namespaces)
                    if ann_url is not None:
                        dataflow['url'] = ann_url.text or ''
                
                dataflows.append(dataflow)
        
        except ET.ParseError as e:
            logger.error(f"Failed to parse SDMX response: {e}")
        
        return dataflows
    
    def parse_series_response(
        self,
        xml_content: str,
        detail: str = "full"
    ) -> List[Dict[str, Any]]:
        """
        Parse series data from SDMX response.
        
        Args:
            xml_content: Raw XML string
            detail: Level of detail ('full', 'dataonly', 'nodata')
            
        Returns:
            List of series dictionaries
        """
        series_list = []
        
        try:
            root = ET.fromstring(xml_content)
            
            # Find all DataSet elements
            for dataset in root.findall('.//message:DataSet', self.namespaces):
                # Get series key (attributes)
                for series_key, series_value in dataset.attrib.items():
                    if series_key.startswith('{'):
                        # Namespaced attribute
                        prefix, attr = series_key.split('}')
                    else:
                        attr = series_key
                    
                    series_list.append({
                        'attribute': attr,
                        'value': series_value
                    })
        
        except ET.ParseError as e:
            logger.error(f"Failed to parse series response: {e}")
        
        return series_list
    
    def parse_structure_response(self, xml_content: str) -> Dict[str, Any]:
        """
        Parse data structure definition from SDMX response.
        
        Args:
            xml_content: Raw XML string
            
        Returns:
            Dictionary with structure definition
        """
        structure = {
            'dimensions': [],
            'attributes': [],
            'measures': []
        }
        
        try:
            root = ET.fromstring(xml_content)
            
            # Find Dimension elements
            for dim in root.findall('.//structure:Dimension', self.namespaces):
                structure['dimensions'].append({
                    'id': dim.get('id', ''),
                    'position': dim.get('position', ''),
                    'conceptRef': dim.get('conceptRef', '')
                })
            
            # Find Attribute elements
            for attr in root.findall('.//structure:Attribute', self.namespaces):
                structure['attributes'].append({
                    'id': attr.get('id', ''),
                    'conceptRef': attr.get('conceptRef', ''),
                    'attachmentLevel': attr.get('attachmentLevel', '')
                })
        
        except ET.ParseError as e:
            logger.error(f"Failed to parse structure response: {e}")
        
        return structure
    
    def extract_dimension_values(self, xml_content: str) -> Dict[str, List[str]]:
        """
        Extract all dimension values from a structure response.
        
        Args:
            xml_content: Raw XML string
            
        Returns:
            Dictionary mapping dimension codes to their values
        """
        values = {}
        
        try:
            root = ET.fromstring(xml_content)
            
            # Find Code elements
            for code in root.findall('.//structure:Code', self.namespaces):
                # Get parent (likely a CodeList)
                parent = code.getparent()
                if parent is not None:
                    cl_id = parent.get('id', '')
                    if cl_id not in values:
                        values[cl_id] = []
                    values[cl_id].append({
                        'value': code.get('value', ''),
                        'id': code.get('id', '')
                    })
        
        except ET.ParseError as e:
            logger.error(f"Failed to extract dimension values: {e}")
        
        return values