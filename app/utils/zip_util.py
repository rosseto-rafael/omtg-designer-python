"""
ZIP Utility for SQL scripts.
This module provides functionality to create ZIP files containing SQL scripts.
"""
import io
import zipfile
from io import BytesIO

class ZipUtil:
    """
    Utility for creating ZIP files containing SQL scripts.
    
    This class provides static methods to create ZIP files from StringIO objects
    containing SQL scripts. It is used to package the generated SQL scripts for
    download by the client.
    """
    
    @staticmethod
    def create_zip_file(ddl_sw, static_sw, dynamic_sw):
        """
        Create a ZIP file containing SQL scripts.
        
        This method takes three StringIO objects containing SQL scripts and
        packages them into a ZIP file in memory. The ZIP file contains three
        files: DDL.sql, static_constraints.sql, and dynamic_constraints.sql.
        
        Args:
            ddl_sw (StringIO): StringIO object containing DDL SQL
            static_sw (StringIO): StringIO object containing static constraints SQL, can be None
            dynamic_sw (StringIO): StringIO object containing dynamic constraints SQL, can be None
            
        Returns:
            bytes: The ZIP file as bytes
        """
        # Create a BytesIO object to hold the ZIP file
        zip_buffer = BytesIO()
        
        # Create a ZIP file
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Add the SQL scripts to the ZIP file
            if ddl_sw is not None:
                zip_file.writestr('DDL.sql', ddl_sw.getvalue())
            
            if static_sw is not None:
                zip_file.writestr('static_constraints.sql', static_sw.getvalue())
            
            if dynamic_sw is not None:
                zip_file.writestr('dynamic_constraints.sql', dynamic_sw.getvalue())
        
        # Get the ZIP file as bytes
        zip_bytes = zip_buffer.getvalue()
        
        # Close the StringIO objects
        if ddl_sw is not None:
            ddl_sw.close()
        if static_sw is not None:
            static_sw.close()
        if dynamic_sw is not None:
            dynamic_sw.close()
        zip_buffer.close()
        
        return zip_bytes
    
    @staticmethod
    def create_zip_file_with_constraints(ddl_sw, constraints_sw):
        """
        Create a ZIP file from StringIO objects containing DDL SQL and combined constraints SQL.
        
        Args:
            ddl_sw: StringIO object containing DDL SQL
            constraints_sw: StringIO object containing combined constraints SQL
            
        Returns:
            bytes: The ZIP file as bytes
        """
        return ZipUtil.create_zip_file(ddl_sw, None, constraints_sw) 